#!/usr/bin/perl

my $some_dir="build/logs";

opendir(DIR, $some_dir) || die "can't opendir $some_dir: $!";
@logs = reverse sort grep { /^.*21.4-mule\.log\.tail$/ && -f "$some_dir/$_" } readdir(DIR);
closedir DIR;

sub log2html {
    my ($dir, $logname)=@_;

    my $file = "$dir/$logname";
    my $date = "unknown";
    my $buildtype = "unknown";

    print "<tr align=\"center\">\n";

    if ($logname =~ /^(.*)_(.*)_(.*)\.log\.tail/) {
	$date = "$1";
	$buildtype = "$2";
	$buildarch = "$3";
    }

    # print "There is a build: $date $buildtype $buildarch\n";

    printf("<td align=\"center\">$date</td>\n");

    # There is only three builds ... but we show 4 as a reminder
    for ($bnum = 1; $bnum <= 4; $bnum++) {
	# Dirty hack. Replace with python ;-)
	if ($bnum == 1) {
	    $buildarch = "21.4-mule";
        } elsif ($bnum == 2) {
	    $buildarch = "21.5-mule";
        } elsif ($bnum == 3) {
	    $buildarch = "21.4-nomule";
        } elsif ($bnum == 4) {
	    $buildarch = "21.5-nomule";
        }

	my $log = "$date" . "_" . "$buildtype" . "_" . "$buildarch.log";
	my $macros = "$date" . "_macro_err_" . "$buildarch.txt";

	# print "The log: $dir/$log\n";
	# print "The macros: $macros\n";

	# print "LOG = $dir/$log\n";
	if ( -f "$dir/$log" ) {
	    open(LOG, "tail -1 $dir/$log |");
	    while(<LOG>) {
		$line = $_;
		if( $line =~ /^Status = (.*)/) {
		    $status = $1;
		    if (!$ARGV[0]) {
			printf("<td class=\"%s\">%s<br><a href=\"%s\">Full</a> | <a href=\"%s\">Tail</a> | <a href=\"%s\">Macros</a></td>\n",
			       $status==0?"buildok":"buildfail",
			       $status==0?"ok":"FAIL", 
			       "$log",
			       "$log.tail",
			       $macros);
		    } else {
			printf("<td class=\"%s\">%s</td>\n",
			       $status==0?"buildok":"buildfail",   
			       $status==0?"ok":"FAIL")
		    }
		}
	    }
	} else {
	    printf("<td class=\"buildfail\" align=\"center\">No build</td>\n");
	}
    }

    print "</tr>\n";
}

# Generate ...

print <<MOO
<!DOCTYPE HTML PUBLIC "-//W3C//DTD HTML 4.01//EN"
  "http://www.w3.org/TR/html4/strict.dtd">

<html>
  <head>
    <link rel="STYLESHEET" type="text/css" href="style.css">
    <meta http-equiv="Content-Type" content="text/html; charset=ISO-8859-1">
    <meta name="author" content="Mats Lidell">
    <title>XEmacs Packages Smoketest</title>
  </head>
  <body>
    <p>
      <a href="http://www.xemacs.org"> <img src="xemacs-smoke.jpg" alt="XEmacs -- Fire and smoke"></a>
    </p>
    <h1>XEmacs Package Smoketest</h1>

    <!-- Produced by:  \$Id$ -->

MOO
;

# Call python function for doing this.
system("./report-urls");

for(@logs) {
    log2html("$some_dir", "$_");
}
print "    </table>";

print "    <p><a href=build-logs>Build history</a></p>\n";

open(F,"news");
while (<F>) {
  print;
}

printf("    <P>Updated: %s</p>\n", `date`);

print "  </body>\n</html>\n";
