($myName = $0) =~ s@.*/@@;

use Carp;
use FileHandle;
use strict;
use vars qw($XEmacsHome $XEmacsWSDir $XEmacsWorkDir $XEmacsBuildDir $XEmacsInstDir $DevDir $LatDir $LatVer);

sub FirstDir {
  foreach my $dir (@_) {
    return $dir if -d $dir;
  }
  die "None of these are directories: @_\n";
}

$XEmacsHome = FirstDir
  "$ENV{XEMACS_HOME}",
  "/project/xemacs",
  "/net/fs/export/project/xemacs",
  "/net/fs.m17n.org/export/project/xemacs";
  # "$ENV{HOME}/x",
  # "/home/martin/x"

# if (! defined $XEmacsHome) {
#   # Look in Martin's home directory
#   use User::pwent;
#   for my $martin_name ("martin", "mrb", "martinb") {
#     my $pw = getpwnam ($martin_name);
#     next unless defined $pw;
#     next unless -d ($pw->dir . "/x");
#     $XEmacsHome = $pw->dir . "/x";
#     last;
#   }
# }

# die "Can't find XEmacsHome\n" unless defined $XEmacsHome;

chomp (my $shost = defined $ENV{HOSTNAME} ? $ENV{HOSTNAME} : `uname -n`);
$shost =~ s/\..*//;

$XEmacsWorkDir  = FirstDir "$ENV{XEMACS_WORK}", "$XEmacsHome/work/$shost";
$XEmacsBuildDir = "$XEmacsWorkDir/build";
$XEmacsInstDir  = "$XEmacsWorkDir/inst";
$XEmacsWSDir    = FirstDir "$ENV{XEMACS_WSDIR}", "$XEmacsHome/ws";
$DevDir         = "$XEmacsWSDir/dev";

sub SYS;

my ($DevMajorVer, $DevMinorVer, $DevBetaVer) =
  split (' ', `. $DevDir/version.sh; echo "\${emacs_major_version} \${emacs_minor_version} \${emacs_beta_version}"`);

my $MajorVer = "${DevMajorVer}.${DevMinorVer}";
# $CurVer = "xemacs-${MajorVer}" . ($DevBetaVer ? "-b${DevBetaVer}" : "");
# if (! -d "$XEmacsHome/$CurVer") {
#   my $OtherVer = $CurVer;
#   $OtherVer =~ s/21\.0/20.5/;
#   $CurVer = $OtherVer if -d "$XEmacsHome/$OtherVer";
# }
# $CurDir   = "$XEmacsHome/$CurVer";
# $CurDir   = "$XEmacsWSDir/cur";

$LatVer   = LatVer();
#$LatDir   = "$XEmacsHome/$LatVer";
$LatDir   = "$XEmacsWSDir/lat";

sub LatVer {
  (reverse sort ByVer
   grep(/^xemacs-(?:\d\d.\d+)(?:-b\d+)?$/, DirList($XEmacsHome)))[0];
}

sub BuildDir {
  return $XEmacsBuildDir;
}

sub LatBuildDir {
  chdirSafe (BuildDir());
  chomp (my $dir = `/bin/ls -Atr | tail -1`);
  return $dir;
}

sub ExportDir {
  return "$XEmacsHome/export";
}

sub Check_CVS_Root_Directory {
  confess "Not a CVS workspace" unless -d "CVS";
  confess "Not an XEmacs root directory" unless -d "lib-src" && -r "version.sh";
}

sub Check_Exportable_CVS_Root_Directory {
  Check_CVS_Root_Directory();
  confess "Architecture-independent files have not been built"
    unless -r "info/internals.info" && -r "lisp/info.elc";
  confess "make distclean has not been run"
    if -e "Makefile" || -e "src/GNUmakefile";
}

sub XEmacs_current_version {
  confess "Where is version.sh?\n" unless -r "version.sh";
  my @result = split (' ', `. version.sh; echo "\${emacs_major_version} \${emacs_minor_version} \${emacs_beta_version}"`);
  push @result, "$result[0].$result[1].$result[2]";
  push @result, "xemacs-$result[3]";
  return @result;
}

sub Variant {
  return "$^O" unless "$^O" eq 'linux';
  return "$^O-libc" .
    (grep (/__GLIBC__\s+2$/, `cat /usr/include/features.h`) ? '2' : '1');
}

sub SunP { Variant() eq 'solaris'; }

sub ImportDir { SunP() ? '/usr/local/src' : '/hack/import'; }

sub SetPkgPATH {
  my $dir = ImportDir() . "/$_[0]/inst/" . Variant() . "/bin";
  $ENV{PATH} = "$dir:$ENV{PATH}" if -d $dir;
}

sub FindPkgDir {
  for (@_) {
    my $dir = ImportDir() . "/$_/inst/" . Variant() . "/bin";
    return $dir if -d $dir;
  }
  if (-x "/usr/local/bin/gcc") { return "/usr/local/bin"; }
  return "/usr/bin";
}

sub cxxP  { `pwd` =~ m@\+[^/]*/(?:src|lwlib)$@ }

sub Hostname { $_ = `uname -n`; s/[\.].*//; chomp; return $_; }

sub Member { my $elt = shift; return scalar grep ($elt eq $_, @_); }

# sub CPUcount { Member (Hostname, qw(mule)) ? 2 : 1; }
sub CPUcount { 1; }

sub DirList {
  my ($dir) = @_;
  opendir (DIR, $dir) or confess "$dir: $!";
  my @files = readdir (DIR);
  closedir (DIR);
  return @files;
}

sub chdirSafe {
  chdir $_[0] or confess "$_[0]: $!\n";
}

sub ByVer {
  my ($ver_a, $beta_a) = ($a =~ /^xemacs-(\d\d\.\d+)(?:-b)?(\d*)$/);
  my ($ver_b, $beta_b) = ($b =~ /^xemacs-(\d\d\.\d+)(?:-b)?(\d*)$/);
  ($ver_a <=> $ver_b) ||
    ($beta_a eq '' ?  1 :
     $beta_b eq '' ? -1 :
     $beta_a <=> $beta_b);
}

sub ParsePath {
  ($_[0] =~ m@/@) ? ($_[0] =~ m@^(.*)/([^/]+)$@) : (".", $_[0]);
}


{
  my @amd_mount_points = ();
  my %dirp = ();

  sub RealPath {
    if (! @amd_mount_points) {
      @amd_mount_points = ! -d "/net" ? () :
	grep (-d, ("/tmp_mnt/net", "/tmp_mnt",
		   "/amd", "/a", "/tmp_net"));
      # warn "\@amd_mount_points=@amd_mount_points\n";
    }

    chomp (my $path = `cd $_[0]; /bin/pwd`);
    for (@amd_mount_points) {
      my $newpath = $path;
      if ($newpath =~ s|^$_/([^/]+)/root/|/net/$1/| ||
	  $newpath =~ s|^$_/|/net/|) {
	# warn "newpath=$newpath\n";
	$dirp{$newpath} = (-d $newpath) if !defined $dirp{$newpath};
	return $newpath if $dirp{$newpath};
      }
    }
    return $path;
  }
}

my %generated = ();

sub SafeOpen {
  open ((my $fh = new FileHandle), $_[0]);
  confess "Can't open $_[0]: $!" if ! defined $fh;
  return $fh;
}

sub SafeClose {
  close $_[0] or confess "Can't close $_[0]: $!";
}

sub WriteStringToFile {
  my $fh = SafeOpen ("> $_[0]");
  print $fh $_[1] or confess "$_[0]: $!\n";
  SafeClose $fh;
}

sub IgnoreFile {
  my ($base, $path) = ($_[0], $_[0]);
  $base =~ s@.*/@@;

  if (! %generated) {
    map { $generated{$_} = 1 }
    qw (configure config.log confdefs.h config.values.in config.values DOC
	config.h paths.h puresize-adjust.h sheap-adjust.h Emacs.ad.h
	TAGS index.texi dynodump.so
	Installation config.status finder-inf.el auto-autoloads.el
	make-docfile ctags etags ootags sorted-doc gnuserv mmencode profile movemail
	wakeup b2m make-path digest-doc cvtmail gnuclient yow fakemail hexl
	prefix-args temacs xemacs
	core NOBYTECOMPILE Installation.el
	gmon.out tcovd);
  }

  return 1 if exists $generated{$base};

  local ($_ = $base);
  return 1 if
    (/\.(?:[oa]|elc|info(?:-[0-9]+)?|rej|orig|PRE|STEVE|stamp)$/ ||
     /[\#~]$/ ||
     /^\.\#/
    );

  # TeX
  return 1 if /\.(o?aux|cps?|dvi|fns?|kys?|log|ops?|pgs?|toc|tps?|vrs?)$/;

  local ($_ = $path);
  return 1 if
    (m@(^|/)(SCCS|CVS|RCS)/@ ||
     m@^(dynodump|src|lib-src|lwlib)/(?:GNU)?[Mm]akefile(\.in)?$@ ||
     $_ eq 'Makefile'    ||
     $_ eq 'GNUmakefile' ||
     m@^lisp/vm/(\.autoload|vm-autoload\.el|vm-search\.el)$@) ;
}

sub DiffIgnoreFile {
  local $_ = $_[0];
  return IgnoreFile($_);
}

sub Left { substr($_[0],0,$_[1]) }

sub gnudiff {
  my $diff = $$ENV{DIFF} || "diff";
  $_[0] = "$diff $_[0]";
  confess "Can't fork: $!\n" unless defined (my $pid = fork());
  if ($pid == 0) { exec @_ or confess "Can't exec @_: $!\n"; } # Child

  waitpid($pid,0);
  confess "Command \"@_\" failed: ".($?<256 ? "signal $?" : "rc=".($?>>8))."\n"
    if $? && $? != 256;
}

sub WSroot {
  my ($dir) = @_;
  confess "$dir: $!" unless -d $dir;
  chomp ($dir = `cd $dir && pwd`);
  confess "$dir: $!" unless -d $dir;

  my ($head, $tail, $pos) = ($dir, "", length($dir) +1);
  while (1) {
    return ($dir, $head, $tail) if -r "$head/version.sh";
    $pos = rindex($dir, "/", $pos - 1);
    confess "Can't find root of workspace for \"@_\""
      if $pos == -1;
    $head = substr($dir, 0, $pos);
    $tail = substr($dir, $pos);
  }
  confess "Can't find root of workspace!: @_";
}

sub FileContents {
  local $/ = undef;
  open (FILE, "< $_[0]") or confess "$_[0]: $!";
  return scalar <FILE>;
}

1;
