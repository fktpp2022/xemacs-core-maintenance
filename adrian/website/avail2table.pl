use strict;

use Getopt::Long;
use Data::Dumper;
use POSIX qw(strftime);
my $ID = '$Id$';

# Generate HTML table with users able to commit to CVS repository path
# directly according to avail definitions provided as commend-line
# argument.
# I use this from ...\xemacs-builds\adrian\website as follows:
# c:\Perl\bin\perl.exe -w "avail2table.pl" -path XEmacs/xemacsweb ../../../CVSROOT/avail

use vars qw(
            @ARGV
            $opt_path
           );

sub main {
    my (@cmd_line) = ($0, @ARGV);
    if (!GetOptions('path=s')) {
        usage();
    }
    unless (scalar @ARGV) {
        @ARGV = ("c:\\Hacking\\cvs.xemacs.org\\XEmacs\\CVSROOT\\avail");
    }

    my %authorized_users;
    my ($availability, $users, $path);
    my @users;

    while (<>) {
        if (m{^\s*((?:un)?avail)\s*}) {
            ($availability, $users, $path) = split(m{[|\n]}x, $_);
            @users = split(m{,}x, $users);
            map {
                if ($availability eq "avail") {
                    if ($opt_path =~ m{$path}x) {
                        $authorized_users{$_} = 1;
                    }
                }
                if ($availability eq "unavail") {
                    if ($opt_path =~ m{$path}x) {
                        delete $authorized_users{$_};
                    }
                }
            } @users;
        }
    } continue {
        close ARGV if eof;      # Not eof()!
    }

      # my $d = Data::Dumper->new([\%authorized_users], [qw(authorized_users)]);
      # print $d->Dump;

      my @authorized_users = sort(keys(%authorized_users));
    my $n = scalar(@authorized_users);
    my $int_sqrt_n = int(sqrt($n));
    # print "n=$n, int_sqrt_n=$int_sqrt_n\n";
    $ID =~ s'\$''g;
    my $produced_by = sprintf("  <!-- Produced by:\n  @cmd_line\n  $ID\n  at %s -->",
                              gmtime() . " UTC");
    print "$produced_by\n";
    #
    # Begin of section produced by:
    # c:\Users\AichnerAd/pl/printfize.pl
    # $Id$
    #
    printf("  <p>\n");
    printf("    The repository at SunSITE.dk went live 2001-08-15.  As of\n");
    printf("    %s, following users can commit their changes to\n",
           strftime("%Y-%m-%d", gmtime));
    printf("    the repository themselves.</p>\n");
    printf("\n");
    #
    # End of section produced by:
    # c:\Users\AichnerAd/pl/printfize.pl
    # $Id$
    #
    printf("  <table border=\"1\">\n");
    printf("    <tbody>\n");
    for (my $i = 0; $i < $n; $i++) {
        unless ($i % $int_sqrt_n) {
            print "      </tr>\n" if $i;
            print "      <tr>\n";
            print "        <!-- one of (td th) -->\n";
        }
        printf("        <td>%s</td>\n", $authorized_users[$i]);
        if ($n - $i == 1) {
            print "      </tr>\n"
        }
    }
    printf("    </tbody>\n");
    printf("  </table>\n");
}

sub usage {
        die( "Usage: perl $0 -path PATH [FILE ...]

Generate HTML table with users able to commit to CVS repository path
directly according to avail definitions provided as command-line
argument.
This table is suitable to be merged to xemacsweb/About/Website.content.

-path PATH
    The XEmacs CVS module path (starting with top-level module name)
    to test availability for.

" );

}

main();
