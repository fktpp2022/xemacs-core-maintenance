use strict;
use English;
use File::Basename;
use File::Find;
use File::Compare;
use Getopt::Long;
use vars qw($opt_convert $opt_help $opt_ignore $opt_quiet);

# Match likely typos like the following:
# "form me", instead of "from me".

my $ID = '$Id$';

my $improper_form_typo_regex = qr{
                    (^|\s+)(form)(\s+(this|the|a|no|one|our|my|your|their|now))
                   }x;

sub main {
    my (@cmd_line) = ($0, @ARGV);
    if (!GetOptions("convert", "help", "quiet")
        or defined($opt_help)) {
        die( "Usage: perl $0 [-convert] [-help] [-ignore REGEXP] [-quiet] DIR [DIR ...]

Produce grep-like output for likely typos like \"form me\", instead of
\"from me\".

-convert        Convert file to correct typo.
-help           Print this help message and exit.
-quiet          Do not print progress messages.
" );
    }
    print STDERR "Produced by:\n@cmd_line\n$ID\n";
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
    my $replacement;
    return unless ($file =~ '\.(el|texi|c|h|mak)\Z');
    print STDERR "Processing $File::Find::name\n";
    open(IN, $file) or die $!;
    if (defined $opt_convert) {
        open(ARGVOUT, ">$newfile") or die $!;
        select(ARGVOUT) or die $!;
    }
    while (<IN>) {
        if (m|$improper_form_typo_regex|i) {
            printf STDERR ("%s:%d:%s", $File::Find::name, $., $_)
              unless defined($opt_quiet);
            $replacement = $1 . "from" . $3;
            s/$&/$replacement/e;
            printf STDERR ("%s:%d:%s", $File::Find::name, $., $_)
              unless defined($opt_quiet);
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
