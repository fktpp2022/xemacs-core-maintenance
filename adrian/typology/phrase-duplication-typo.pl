use strict;

# Match likely typos like the following:
# I cannot cannot think.
# I have to have to check more carefully.

# EXAMPLE (Windows 2000/Cygwin):
# cd c:\Hacking\cvs.xemacs.org\XEmacs\xemacs-21.4\man\
# c:\cygwin\bin\find . -name "*.texi" -exec perl %HOME%\pl\phrase-duplication-typo.pl \{\} ;
my $phrase_duplication_regex = qr{
                    (^|\s+)([-a-zA-Z_][-a-zA-Z_0-9]*(\s+[-a-zA-Z_][-a-zA-Z_0-9]*)*)\s+\2\b
                   }x;

while (<>) {
    if (m|$phrase_duplication_regex|) {
        printf "%s:%d:%s", $ARGV, $., $_;
    }
} continue {
    close ARGV  if eof;         # Not eof()!
}
