use strict;
use Data::Dumper;
use English;
use File::Find;
use File::Spec::Unix;
use Getopt::Long;

# Adrian Aichner (APA), <adrian@xemacs.org>, The XEmacs Project, 2003-09-20.
my $ID = '$Id$';

# Read in whole file to allow multi-line matching on the entries.
# undef $INPUT_RECORD_SEPARATOR;

use vars qw($opt_debug $opt_help);

my $texi_structure_regex = qr {
                               ^\@dircategory\s+(.+)
                           }x;

my $dircategory;

sub main {
    my (@cmd_line) = ($0, @ARGV);
    if (!GetOptions("debug", "help") or defined $opt_help) {
        die("Usage: perl $0 [-debug] DIR

Report matching lines in XEmacs texi files.\n");
    }
    print STDERR "Produced by:\n  @cmd_line\n  $ID\n";
    unless (scalar @ARGV) {
        @ARGV = (q{C:\DOCUME~1\AICHNE~1\LOCALS~1\Temp\packages});
        print STDERR "Defaulting \@ARGV to @ARGV\n";
    }
    for (@ARGV) {
        find(\&handle_all_files , ("$_"));
    }
    my $d = Data::Dumper->new([$dircategory], qw(dircategory));
    print STDERR $d->Dump if (defined $opt_debug);
    my ($key, $val);
    #     while (($key, $val) = each(%{sort {
    #         scalar(keys(%{$dircategory->{$b}})) <=> scalar(keys(%{$dircategory->{$a}}))
    #     } %{$dircategory}})) {
    while (($key, $val) = each(%{$dircategory})) {
        printf(STDERR "dircategory \"%s\" is used by %d .texi files:\n",
               $key, scalar(keys(%{$val})));
        foreach (sort keys(%{$val})) {
            printf(STDERR "\t%s\n", $_);
        }
    }
}

sub handle_all_files {
    my $file = $_;
    return unless ($file =~ '.texi\Z');
    print STDERR "Processing $File::Find::name\n" if (defined $opt_debug);
    open(IN, $file) or die $!;
    while (<IN>) {
        if (/$texi_structure_regex/) {
            $dircategory->{$1}->{File::Spec::Unix->abs2rel($File::Find::name, $File::Find::topdir)} = 1;
            printf STDERR "%s:%d:%s",
              $File::Find::name, $., $_ if (defined $opt_debug);
            last;
        }
        if (eof(IN)) {
            $dircategory->{"NO DIRCATEGORY IN FILE"}->{File::Spec::Unix->abs2rel($File::Find::name, $File::Find::topdir)} = 1;
        }
    }
    close IN;
}

main();
