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

my $texi_structure_dircategory_regex = qr {
                                           ^\@dircategory\s+(.+)
                           }x;

my $texi_structure_node_regex = qr{
                                   ^\@node\b
}x;

my $texi_structure_direntry_regex = qr{
                                       ^\@direntry\b
}x;

my $texi_structure_end_direntry_regex = qr{
                                           ^\@end\ direntry\b
}x;

my $texi_structure_menu_regex = qr{
                                   # entry = $2
                                   ^\*\ (([^:]+):\s*)?
                                   # file = $4
                                   (\(([^\)]+)\))?
                                   # node = $5
                                   ([^:,.\t]+)?
                                   # description = $7
                                   ([:,.\t](.+(\n[^*][^ ].+)*))?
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
        @ARGV = (
                 q{C:\DOCUME~1\AICHNE~1\LOCALS~1\Temp\packages},
                 # q{c:\Hacking\cvs.xemacs.org\XEmacs\xemacs-21.5},
                );
        print STDERR "Defaulting \@ARGV to @ARGV\n";
    }
    for (@ARGV) {
        find(\&handle_all_files , ("$_"));
    }
    my $d = Data::Dumper->new([$dircategory], [qw($dircategory)]);
    print STDERR $d->Dump if (defined $opt_debug);
    my ($key, $val);
    #     while (($key, $val) = each(%{sort {
    #         scalar(keys(%{$dircategory->{$b}})) <=> scalar(keys(%{$dircategory->{$a}}))
    #     } %{$dircategory}})) {
    while (($key, $val) = each(%{$dircategory})) {
        if ($key) {
            printf(STDERR "dircategory \"%s\" is used by %d .texi files:\n",
                   $key, scalar(keys(%{$val})));
        }
        else {
            printf(STDERR "no dircategory is used by %d .texi files:\n",
                   scalar(keys(%{$val})));
        }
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
    my $category;
    my $relative_filename = File::Spec::Unix->abs2rel(
                                                      $File::Find::name,
                                                      $File::Find::topdir);
    while (<IN>) {
        if (m{$texi_structure_node_regex}) {
            # dircategoy and direntry commands are only noticed by
            # install-info # if they appear before the first node
            # entry, accodring to
            # (Info-goto-node "(texinfo)Installing Dir Entries")
            last;
        }
        if (m{$texi_structure_dircategory_regex}) {
            $category = "$1";
            unless (defined $dircategory->{$1}->{$relative_filename}) {
                $dircategory->{$1}->{$relative_filename} = [];
            }
            printf STDERR "%s:%d:%s",
              $File::Find::name, $., $_ if (defined $opt_debug);
        }
        if (m{$texi_structure_direntry_regex}m) {
            my $line = $.;
            do {
                $_ .= <IN>;
            } while (not m{$texi_structure_end_direntry_regex}gm);
            s{$texi_structure_end_direntry_regex}{};
            while (m{$texi_structure_menu_regex}mg) {
                printf(STDERR "%s:%d:%s",
                       $File::Find::name, $line, $_) if (defined $opt_debug);
                push @{$dircategory->{$category}->{$relative_filename}},
                  {
                   q{entry} => defined $2 ? qq{$2} : "",
                   q{file} => defined $4 ? qq{$4} : "",
                   q{node} => defined $5 ? qq{$5} : "",
                   q{description} => defined $7 ? qq{$7} : "",
                  };
            }
        }
    }
    close IN;
}

main();
