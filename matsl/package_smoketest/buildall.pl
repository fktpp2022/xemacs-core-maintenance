#!/usr/bin/perl
# $Id$

# use this time for all time stamps so that they remain the same all over
my ($sec,$min,$hour,$mday,$mon,$year,$wday,$yday,$isdst) = gmtime(time);

use Fcntl ':flock';

# Ignore files that we don't want to start a rebuild just because they
# were changed. Could be because they are textfiles only or that they
# are generated and can't be trusted for real changes.
$ignoreEntries = "(INSTALL|README|CHANGES|ChangeLog)";

sub getentries {
    my @entries;
    open(FIND, "find $dirs -name Entries | grep -v '/unsupported/' |");

    while (<FIND>) {
        chomp;
        open(SINGLE, "<$_");
        while(<SINGLE>) {
	    if ($_ =~ m|^/$ignoreEntries/|) {
		# print "Ignore entry: $_\n";
		next;
	    }
            push @entries, $_;
        }
        close(SINGLE);
    }

    return @entries;
}

# Deprecated: $ignoreEntries replaces this below.
# Pattern for finding stuff that can be changed. Is generated but also
# checked in. We ignore those for now.
$generated = "INSTALL|README|CHANGES";

sub checkdiff {

    my $difference=0;

    my @before = getentries();

    `cvs -Q -z3 up -AdP >/dev/null 2>&1`;

    my @after = getentries();

    if (scalar(@before) != scalar(@after)) {
	print "Difference", scalar(@before), " != ", scalar(@after), "\n";
        $difference=1;
    }
    else {
        for ($i=0; $i<scalar(@before); $i++) {
            if ($after[$i] ne $before[$i]) {
		if ($after[$i] =~ m/latin-unity-tables.el/) {
		    print "We have found a difference in latin-unity-table but we ignore that. Its generated\n";
		} elsif ($after[$i] =~ m|^/$generated/|) {
		    print "This, ", $after[$i], ", is also a generated file. Ignore it.\n";
		} else {
		    print "Difference:", $after[$i], " ne ", $before[$i], "\n";
		    $difference=1;
		    last;
		}
            }
        }
    }
    return $difference;
}

my $pwd = `pwd`;
chomp $pwd;

open(LOG, ">> build/logs/build-logs") || die "Can't open $!";
my $date=sprintf("%04d-%02d-%02d_%02d:%02d", $year+1900, $mon+1, $mday, $hour, $min);

if (!flock(LOG, LOCK_EX|LOCK_NB)) {
    close(LOG);
    open(LOG, ">> build/logs/build-logs-stopped") || die "Can't open $!";
    print LOG $date, ": A build is already running. Don't start another one.\n";
    exit(0);
}

chdir "build/packages";
# chdir "build/packages/mule-packages/latin-unity";

my $difference;

if (!$ARGV[0]) {
    $difference=checkdiff();
}
else {
    $difference = 1; # force
}

chdir $pwd;

if ($difference) {
    print LOG $date, ": We should be building this. Do it!\n";
    system "./xemacs-smoketest.py";
} else {
    print LOG $date, ": We need not build this. Nothing new.\n";
}

# clean old stuff
system "find build/logs -name '*.log' -mtime +30 -exec rm '{}' ';'";
system "find build/logs -name '*.tail' -mtime +30 -exec rm '{}' ';'";
system "find build/logs -name '*_macro_err_*.txt' -mtime +30 -exec rm '{}' ';'";
system "find build/logs -name '*.tgz' -mtime +30 -exec rm '{}' ';'";

# Make index page
system "./showlogs.py > build/logs/index.html";

# Make mail
# system "./showlogs.pl 1 > build/logs/nologs.html";

close(LOG);
flock(LOG, LOCK_UN);
