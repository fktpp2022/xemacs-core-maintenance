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

my $generic_text_regex = qr {
                             \#\ This\ XEmacs\ package\ contains\ independent\ single\ file\ lisp\ packages
                           }x;

sub main {
    my (@cmd_line) = ($0, @ARGV);
    if (!GetOptions("debug", "help") or defined $opt_help) {
        die("Usage: perl $0 [-debug] DIR

Report/convert matching lines in XEmacs Makefile files.\n");
    }
    print STDERR "Produced by:\n  @cmd_line\n  $ID\n";
    unless (scalar @ARGV) {
        @ARGV = (
                 q{c:\Hacking\cvs.xemacs.org\XEmacs\packages},
                 # q{c:\Hacking\cvs.xemacs.org\XEmacs\xemacs-21.5},
                );
        print STDERR "Defaulting \@ARGV to @ARGV\n";
    }
    for (@ARGV) {
        find(\&handle_all_files , ("$_"));
    }
}

sub handle_all_files {
    my $file = $_;
    return unless ($file =~ '\AMakefile\Z');
    print STDERR "Processing $File::Find::name\n" if (defined $opt_debug);
    open(IN, $file) or die $!;
    my $category;
    my $relative_filename = File::Spec::Unix->abs2rel(
                                                      $File::Find::name,
                                                      $File::Find::topdir);
    while (<IN>) {
        if (m{$generic_text_regex}) {
            printf STDERR "%s:%d:%s",
              $File::Find::name, $., $_ if (defined $opt_debug);
        }
    }
    close IN;
}

main();
