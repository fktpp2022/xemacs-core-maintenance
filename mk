: #-*- Perl -*-
eval 'exec perl -w -S $0 ${1+"$@"}' # Portability kludge
    if 0; # Author: Martin Buchholz

BEGIN { do (substr($0,0,rindex($0,"/")) . "/XEmacs.pm") }
use strict;
use vars qw($XEmacsHome $myName);

my $usage="
Usage: $myName [make-args]

A front end for GNU make that:
- filters out bogus warnings
- runs with a parallelization factor of 2 if `appropriate'.
";

die $usage if grep (/^-h/, @ARGV);

# Use ptys to avoid buffering delays
BEGIN {
  # I fixed the bug indicated by the following comment!
  #
  # On some systems, I can't figure out how to determine if the
  # subprocess has exited.
  # exec 'make', @ARGV if $^O eq 'irix' || $^O eq 'hpux';
  eval {
    require IO::Handle;
    require IO::Pty;
    require POSIX;
  };
  exec 'make', @ARGV if $@;
}

my $pty = new IO::Pty;
my $debug = 0;

die "Can't fork: $!\n" unless defined (my $pid = fork());
if ($pid == 0) {		# Child
  POSIX::setsid() or die "$myName: setsid: $!\n";
  my $tty     = $pty->slave();
  my $ttyname = $tty->ttyname();
  #printf "%s %d %s\n", $pty->ttyname, fileno ($pty), fileno ($tty);
  open(STDIN, "<&". $tty->fileno()) || die "$myName: Can't dup $ttyname: $!\n";
  open(STDOUT,">&". $tty->fileno()) || die "$myName: Can't dup $ttyname: $!\n";
  open(STDERR,">&". $tty->fileno()) || die "$myName: Can't dup $ttyname: $!\n";
  close $pty;
  warn "child tty: " . `tty` if $debug;
  exec 'mk-xemacs', @ARGV;
}

use vars '$diep'; $diep = 0;

my $wait_rc = undef;
sub REAPER {
  return if $pid != wait();
  $wait_rc = $?;
  warn "exited\n" if $debug;
  die if $diep;
}
$SIG{CHLD} = \&REAPER;

warn "parent tty: " . `tty` if $debug;

#sub input_available {
#  my $fh = shift;
#  my $rin = '';
#  vec($rin, $fh->fileno(),1) = 1;
#  return scalar select ($rin, undef, undef, 0);
#}

{
  my $accum = '';

  sub make_output {
    $accum .= shift;
    foreach ($accum =~ /(.*\n)/gmo) {
      tr/\r//d;
      next if m@(?:png|XmP|libpq-fe|Display)\.h:[0-9]+: warning: .*shadows global declaration@o;
      next if m@^(?:\s+|In file included )from \S+:[0-9]+[,:]$@o;

      next if m@/X11/.*\.h:.*isn.t a prototype@o;
      next if m@Warning: [A-Za-z0-9_]+ is defined but not used\.$@o;
      next if m@^[0-9]+ Warning\(s\) detected\.$@o;
      next if m@^"/usr/demo/SOUND/include.*"@o;
      next if m@/lib-src/(?:e|oo)tags\.c[:\"]@o;
      next if m@^/usr/openwin/include/X11/.*\.h:.* warning: .*defaults to@o;
      # next if m@^/.*/X11/.*\.h:.* warning: (?:return-)?type.*defaults to \`int\'@;
      # next if m@^(?:return-)?type of \`X[a-zA-Z]+\' defaults to \`int\'@;
      next if m@warning: empty translation unit$@o;
      next if m@warning: ANSI C\+\+ forbids declaration .* with no type$@o;
      next if m@^/usr/include/ctype.h@o;
      next if m@/lib/gcc-lib/.*va_list@o;
      next if m@-xarch=.* is not portable@o;
      # HP-UX 10.20 broken header file
      next if m@^/usr/include/sys/ptyio.h:.*within comment@o;
      # Stupid unixware compiler messages
      next if m@^UX:.*end-of-loop code not reached@o;
      print;
    }
    my $pos = rindex($accum, "\n");
    $accum = $pos == -1 ? $accum : substr($accum, $pos+1);
  }

  sub finish_make_output {
    print $accum;
    $accum = '';
  }
}

while (1) {
  my $buffer;

  warn "select\n" if $debug;
  my $readfds  = '';
  my $errorfds = '';
  my $fdfound;
  vec ($readfds,  fileno ($pty), 1) = 1;
  vec ($errorfds, fileno ($pty), 1) = 1;
  eval { # make select() interruptible
    local $diep = 1;
    $fdfound = select ($readfds,undef,$errorfds, defined $wait_rc ? 0 : undef);
  };
  last if !defined $fdfound || ($fdfound != 1);
  warn "select done fdfound=$fdfound readfds=$readfds errorfds=$errorfds\n" if $debug;
  
  my $nfound = sysread ($pty, $buffer, 4096);
  warn "nfound=$nfound\n" if $debug;
  last if !defined $nfound || ($nfound == 0);
  make_output $buffer;
}

finish_make_output();
if (defined $wait_rc) {
  die "make failed: signal $wait_rc\n"
    if $wait_rc && $wait_rc < 256;
  exit ($wait_rc>>8);
}
