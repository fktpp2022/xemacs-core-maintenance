#!/usr/bin/perl

# $Id$

my $some_dir="build/logs";

opendir(DIR, $some_dir) || die "can't opendir $some_dir: $!";
@logs = reverse sort grep { /^.*1\.log\.tail$/ && -f "$some_dir/$_" } readdir(DIR);
closedir DIR;

sub log2html {
    my ($dir, $logname)=@_;

    my $file = "$dir/$logname";
    my $date = "unknown";
    my $buildtype = "unknown";

    print "<tr align=\"center\">\n";

    if ($logname =~ /^(.*)_(.*)_(.*)-(\d)\.log\.tail/) {
	$date = "$1_$2";
	$buildtype = $3;
	$buildnum = $4;
    }

    printf("<td align=\"center\">$date</td>\n");
    # printf("<td><a href=%s>%s</a></td>\n", $date . "_$buildtype-$buildnum.log", $date . "_$buildtype-$buildnum.log");
    # printf("<td><a href=%s>%s</a></td>\n", $date . "_$buildtype-$buildnum.log", $date . "_$buildtype-$buildnum.log");
    # printf("<td><a href=%s>%s</a></td>\n", $date . "_$buildtype-$buildnum.log", $date . "_$buildtype-$buildnum.log");
    # printf("<td><a href=%s>%s</a></td>\n", $date . "_$buildtype.log.tail", $date . "_$buildtype.log.tail");

    for ($bnum = 1; $bnum < 7; $bnum++) {
	my $log = "$date" . "_$buildtype-$bnum.log";
	my $macros = "$date" . "_macro_err_" . "$bnum.txt";
	# print "LOG = $dir/$log\n";
	if ( -f "$dir/$log" ) {
	    open(LOG, "tail -1 $dir/$log |");
	    while(<LOG>) {
		$line = $_;
		if( $line =~ /^Status = (.*)/) {
		    $status = $1;
		    if (!$ARGV[0]) {
			printf("<td class=\"%s\">%s<br><a href=%s>Full</a> | <a href=%s>Tail</a> | <a href=%s>Macros</a></td>\n",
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
	    printf("<td align=\"center\">No build</td>\n");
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
MOO
;

open(F,"news");
while (<F>) {
  print;
}

print "    <table border=2 width=\"100%\"><tr><th>Builds</th><th>21.4 mule</th><th>21.5 mule</th><th>21.1 mule</th><th>21.4 NO mule</th><th>21.5 NO mule</th><th>21.1 NO mule</th>\n";
for(@logs) {
    log2html("$some_dir", "$_");
}
print "    </table>";

print "    <p><a href=build-logs>Build history</a></p>\n";
printf("    <P>Updated: %s</p>\n", `date`);

print "  </body>\n</html>\n";
