use strict;
use English;
use File::Basename;
use File::Find;
use File::Compare;
use Getopt::Long;
use vars qw($opt_convert $opt_help $opt_ignore $opt_quiet);

# Match likely typos like the following:
# I cannot cannot think.
# I have to have to check more carefully.

my $ID = '$Id$';

my $phrase_duplication_regex =
  qr{
     (^|\s+)([-a-zA-Z_][-a-zA-Z_0-9]*(\s+[-a-zA-Z_][-a-zA-Z_0-9]*)*)\s+\2\b
 }x;


sub main {
    my (@cmd_line) = ($0, @ARGV);
    if (!GetOptions("convert", "help", "ignore=s", "quiet")
        or defined($opt_help)) {
        die( "Usage: perl $0 [-convert] [-help] [-ignore REGEXP] [-quiet] DIR [DIR ...]

Produce grep-like output for likely phrase duplication typos,
optionally remove duplication.

-convert        Remove duplication.
-help           Print this help message and exit.
-ignore REGEXP  Ignore duplications matching REGEXP.
-quiet          Do not print progress messages.
" );
    }
    $opt_ignore = 'qr{(bad|evil\s+evil|kludge|much|nil|note|oink|t|urk|very|warning|way|xxx|yuck)\b}ix' unless defined($opt_ignore);
    $opt_ignore = eval($opt_ignore);
    print STDERR "Produced by:\n@cmd_line\n$ID\n";
    printf STDERR ("Ignoring duplication regexp: \"$opt_ignore\"\n")
      unless defined($opt_quiet);
    if (scalar @ARGV) {
        for (@ARGV) {
            find(\&handle_all_files , ("$_"));
        }
    }
}

sub handle_all_files {
    my $file = $_;
    my $newfile = $file . ".new";
    my $origfile = $file . ".orig";
    my $duplication;
    my $replacement;
    return unless ($file =~ '\.(el|texi|c|h|mak)\Z');
    print STDERR "Processing $File::Find::name\n";
    open(IN, $file) or die $!;
    if (defined $opt_convert) {
        open(ARGVOUT, ">$newfile") or die $!;
        select(ARGVOUT) or die $!;
    }
    while (<IN>) {
        if (m|$phrase_duplication_regex|) {
            $duplication = "$&";
            $replacement = "$1$2";
            unless ($2 =~ m{$opt_ignore}) {
                printf STDERR ("%s:%d:DUPLICATION:%s:%s", $File::Find::name, $., $duplication, $_)
                  unless defined($opt_quiet);
                s/$duplication/$replacement/eg;
                printf STDERR ("%s:%d:%s", $File::Find::name, $., $_)
                  unless defined($opt_quiet);
            }
        }
        print if (defined $opt_convert);
    }
    close IN;
    if (defined $opt_convert) {
        select(STDOUT);
        close ARGVOUT;
        if (compare($newfile, $file)) {
            # $newfile is different from original $file!
            rename($file, $origfile) or die $!;
            rename($newfile, $file) or die $!;
            # Not commiting the file HERE is actually a feature!
            # Please review each file before commiting it.
        }
    }
}

main();
