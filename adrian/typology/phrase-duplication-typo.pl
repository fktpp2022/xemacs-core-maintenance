use strict;
use English;
use File::Basename;
use File::Find;
use File::Compare;
use Getopt::Long;
use vars qw($opt_convert);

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
    # GetOptions("convert");
    print STDERR "Produced by:\n@cmd_line\n$ID\n";
    if (scalar @ARGV) {
        for (@ARGV) {
            find(\&handle_all_files , ("$_"));
        }
    } else {
        die( "Usage: perl $0 [-convert] DIR [DIR ...]

Produce grep-like output for likely phrase duplication typos.\n" );
    }
}

sub handle_all_files {
    my $file = $_;
    my $newfile = $file . ".new";
    my $origfile = $file . ".orig";
    return unless ($file =~ '\.(el|texi|c|h|mak)\Z');
    print STDERR "Processing $File::Find::name\n";
    open(IN, $file) or die $!;
    if (defined $opt_convert) {
        open(ARGVOUT, ">$newfile") or die $!;
        select(ARGVOUT) or die $!;
    }
    while (<IN>) {
        if (m|$phrase_duplication_regex| and $2 ne "nil" and $2 ne "t") {
            printf STDERR "%s:%d:%s", $File::Find::name, $., $_;
            s/\&/$1$2/g;
            printf STDERR "%s:%d:%s", $File::Find::name, $., $_;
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
