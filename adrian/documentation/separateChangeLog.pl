#! /usr/local/bin/perl -w

# Break down entries of a ChangeLog file into their logical components.
# Adrian Aichner, Teradyne GmbH Munich, Tue., Jun. 30, 1998.

use strict;
use Data::Dumper;
use English;
use File::Spec;
use File::Basename;

# Read in whole ChangeLog to allow multi-line matching on the entries.
undef $INPUT_RECORD_SEPARATOR;

# Regular Expression definitions, creating one back-reference each.
my $dpat = qr{
    (
     [0-9]{4}			# 4-digit year number
     -				# hyphen
     [0-9]{2}			# 2-digit month number
     -
     [0-9]{2}			# 2-digit day number
    )
}x;
my $npat = qr{
    \s+(.+?)\s+			# A name
}x;
my $mpat = qr{
    (<.+>)			# a mail address
}x;
# Don't create back-references for inner parenthetic RE sub-expressions.
my $tpat = qr{
    (
     \n(?:[ \t]+.+\n+)+		# A changelog text block
    )
}x;
my $entry_regex = qr{
		     ^(\t\*\s+([^:(]+).+(\n\t[^*].+)*)
}x;
my @headers;
my $changelog;

# See whether we got the REs right.
# print "$dpat:$npat:$mpat:$tpat\n";

while (<>) {
    chdir(dirname($ARGV)) or die;
    # Iterate through each ChangeLog entry while there are any.
    while (m{$dpat$npat$mpat\n$tpat}g) {
	# Declare variables to store matched text pieces.
	my ($date, $mail, $name, $text);
	# Assign matched sub-strings to mnemonic variables.
	($date, $name, $mail, $text) = ($1, $2, $3, $4);
	unless ($headers[-1] eq "$date  $name  $mail") {
	    push @headers, "$date  $name  $mail";
	}
	while ($text =~ m{$entry_regex}mg) {
	    my $entry = $1;
	    # Split relative path of file in change description.
	    my ($volume,$directory,$file) = File::Spec->splitpath($2);
	    my $file_regex = quotemeta($2);
	    $entry =~ s{$file_regex}{$file};
	    push @{$changelog->{File::Spec->catfile(($directory or "."), "ChangeLog.new")}->{$headers[-1]}}, "$entry";
	    # Use these variables throughout the program.
	    # print "$volume,$directory,$file\n{$date}\n{$name}\n{$mail}\n{$entry}\n";
	}
    }
}
my $d = Data::Dumper->new([\@headers], [qw(headers)]);
print $d->Dump;
# $d = Data::Dumper->new([$changelog], [qw(changelog)]);
# print $d->Dump;
my $changelog_file;
for $changelog_file (keys %{$changelog}) {
    print "<$changelog_file>\n";
    open FH, "> $changelog_file";
    my $date_entries;
    for $date_entries (@headers) {
	if (exists $changelog->{$changelog_file}->{$date_entries}) {
	    print FH "$date_entries\n\n";
	    my $entry;
	    for $entry (@{$changelog->{$changelog_file}->{$date_entries}}) {
		print FH "$entry\n";
	    }
	    print FH "\n";
	}
    }
    close FH;
}
