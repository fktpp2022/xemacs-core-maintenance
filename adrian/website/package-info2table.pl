use strict;
use Data::Dumper;
use English;
use File::Find;
use File::Spec::Unix;
use Getopt::Long;

# Generate a HTML table suitable to update
# xemacsweb\Develop\packages.content
# via ediff from the package-info.in files in a local packages tree.
# This approach was chosen over reading package-get-base lisp data,
# because this script may also be used to systematically modify
# package-info.in files.
#
# STDERR is used for progress and table output, because STDOUT may be
# used in the future to modify package-info.in files.
#
# Yes, the local package tree has to be complete to do a full update,
# but using ediff even selective updates of packages.content are easy
# to do.
# Adrian Aichner (APA) <adrian@xemacs.org>, 2003-06-28.
my $ID = '$Id$';

# Read in whole file to allow multi-line matching on the entries.
undef $INPUT_RECORD_SEPARATOR;

use vars qw($opt_debug $opt_help);

my $mule_packages;
my $xemacs_packages;

sub main {
    my (@cmd_line) = ($0, @ARGV);
    if (!GetOptions("debug", "help") or defined $opt_help) {
        die("Usage: perl $0 [-debug] DIR

Generate HTML table from local package-info.in files to update
 xemacsweb/Develop/packages.content.\n");
    }
    unless (scalar @ARGV) {
        @ARGV = ("c:\\Hacking\\cvs.xemacs.org\\XEmacs\\packages");
    }
    for (@ARGV) {
        find(\&handle_all_files , ("$_"));
    }
    #     my $d = Data::Dumper->new([$mule_packages], [qw($mule_packages)]);
    #     print $d->Dump();
    #     $d = Data::Dumper->new([$xemacs_packages], [qw($xemacs_packages)]);
    #     print $d->Dump();
    $ID =~ s'\$''g;
    my $produced_by = sprintf("  <!-- Produced by:\n  @cmd_line\n  $ID\n  at %s -->",
                              gmtime() . " UTC");
    print STDERR "$produced_by\n";
    #
    # Begin of section produced by:
    # C:\Users\AichnerAd\pl\printfize.pl -p
    #
    printf(STDERR "  <table align=\"center\" border=\"3\" cellspacing=\"1\" cellpadding=\"1\" width=\"90%%\">\n");
    printf(STDERR "    <caption>XEmacs packages</caption>\n");
    printf(STDERR "    <tr><th>Package name</th><th>CVS name</th><th>Tree location</th><th>Description</th></tr>\n");
    printf(STDERR "    <tr><td align=\"center\" colspan=\"4\"><a name=\"standard\">Standard packages</a></td></tr>\n");
    my ($key, $value);
    foreach $key (sort keys %{$xemacs_packages}) {
        $value = $xemacs_packages->{$key};
        printf(STDERR "    <tr><td>%s</td><td>%s</td><td><a name=\"%s\" href=\"http://cvs.xemacs.org/viewcvs.cgi/XEmacs/packages/%s/\">%s/</a></td><td>%s</td></tr>\n", $key, $key, $key, $value->{directory}, $value->{directory}, ($value->{description} or "No Description"));
    }
    printf(STDERR "    <tr><td align=\"center\" colspan=\"4\"><a name=\"mule\">MULE (MUltiLingual Emacs) packages</a></td></tr>\n");
    foreach $key (sort keys %{$mule_packages}) {
        $value = $mule_packages->{$key};
        printf(STDERR "    <tr><td>%s</td><td>%s</td><td><a name=\"%s\" href=\"http://cvs.xemacs.org/viewcvs.cgi/XEmacs/packages/%s/\">%s/</a></td><td>%s</td></tr>\n", $key, $key, $key, $value->{directory}, $value->{directory}, ($value->{description} or "No Description"));
    }
    printf(STDERR "  </table>\n");
    #
    # End of section produced by:
    # C:\Users\AichnerAd\pl\printfize.pl -p
    #
}

sub handle_all_files {
    my $file = $_;
    return unless ($file =~ '\A(package-info.in)\Z');
    print STDERR "Processing $File::Find::name\n" if (defined $opt_debug);
    open(IN, $file) or die $!;
    while (<IN>) {
        my $package = "";
        my $description = "";
        if (/^\((.*)/) {
            printf STDERR "%s:%d:%s",
              $File::Find::name, $., $_ if (defined $opt_debug);
            $package = $1;
        }
        if (/\n\s+description\s+"([^"]+)"/) {
            $description = $1;
            printf STDERR "%s:%d:%s",
              $File::Find::name, $., $_ if (defined $opt_debug);
            if ($package ne "") {
                if ($File::Find::dir =~ m{[\\/]mule-packages[\\/]}) {
                    $mule_packages->{$package}->{description} = $description;
                    $mule_packages->{$package}->{directory} = File::Spec::Unix->abs2rel("$File::Find::dir", $File::Find::topdir);
                } elsif ($File::Find::dir =~ m{[\\/]xemacs-packages[\\/]}) {
                    $xemacs_packages->{$package}->{description} = $description;
                    $xemacs_packages->{$package}->{directory} = File::Spec::Unix->abs2rel("$File::Find::dir", $File::Find::topdir);
                }
            }
        }
    }
    close IN;
}

main();
