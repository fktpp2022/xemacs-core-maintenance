use strict;

# Match likely typos like the following:
# "form me", instead of "from me".

# EXAMPLE (Windows 2000/Cygwin):
# cd c:\Hacking\cvs.xemacs.org\XEmacs\xemacs-21.4\man\
# c:\cygwin\bin\find . -name "*.texi" -exec perl %HOME%\pl\improper-form-typo.pl \{\} ;
my $improper_form_typo_regex = qr{
                    (^|\s+)(form)\s+(this|the|a|no|one|our|my|your|their|now)
                   }x;

while (<>) {
    if (m|$improper_form_typo_regex|i) {
        printf "%s:%d:%s", $ARGV, $., $_;
    }
} continue {
    close ARGV  if eof;         # Not eof()!
}
