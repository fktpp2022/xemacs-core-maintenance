use strict;

# Match likely typos like the following:
# An long explanation is unnecessary.
# An 5-foot sword

# EXAMPLE (Windows 2000/Cygwin):
# cd c:\Hacking\cvs.xemacs.org\XEmacs\xemacs-21.4\man\
# c:\cygwin\bin\find . -name "*.texi" -exec perl %HOME%\pl\improper-an-typo.pl \{\} ;
# Compilation started at Fri Jul 05 16:19:22 2002 +0200 (W. Europe Daylight Time)
# ./lispref/control.texi:925:condition superclasses has an @code{display-error} property, that
# ./lispref/mule.texi:808:registers, specifying an 7 or 8 bit environment, and specifying whether
# ./lispref/packaging.texi:464:A single-file package is an collection of thematically related but
# ./lispref/text.texi:2764:rfc1321.  Given a message of arbitrary length, MD5 produces an 128-bit
# ./standards.texi:1670:Specify an HTTP proxy.
# ./widget.texi:72:An button item only intended for use in choices.  When invoked, the user
# ./xemacs/menus.texi:226:@c point an the mark as well as regions selected with the mouse. To change

# Compilation finished at Fri Jul 05 16:19:37

my $improper_an_typo_regex = qr{
                                \ban\s+(\@[a-z]+\{|\`+|\")?[b-dghjkp-qtvwyz0-79]
                                |
                                # be conservative in error detection
                                # until we upgrade to vowel sound regex.
                                # Hmmh, u... often sounds like yu
                                # (user), o... like w (one) requiring
                                # "a".
                                \ba\s+(\@[a-z]+\{|\`+|\")?[aei8]
                               }xi;

while (<>) {
    if (m|$improper_an_typo_regex|) {
        printf "%s:%d:%s", $ARGV, $., $_;
    }
} continue {
    close ARGV if eof;         # Not eof()!
}
