:                               # -*-Perl-*-
  eval 'exec perl -w -S $0 ${1+"$@"}' # Portability kludge
  if 0;
#! /usr/local/bin/perl
#
# Adrian Aichner, Teradyne GmbH. Munich, Sat, May. 06 1995.
#
# $Id$
#

use strict;
use Getopt::Long;
use APA::Usage;
use CGI;

my %options = (
               "list" => "Include all HTML Lists in the index.",
               "headline" => "Include all HTML Headings in the index.",
               "help" => "Print this help message only.",
               "prefix=s" => "Prefix every line added by STRING.",
               "sort" => "Sort the index lexically.",
               "where=s" => "REGEXP specifying where to insert index.",
              );

use vars qw(
            $opt_list
            $opt_headline
            $opt_help
            $opt_prefix
            $opt_sort
            $opt_where
           );

my $dtd_regex = qr{
                   # 
                   \s*<!DOCTYPE\s+(\w+)\s+PUBLIC\s+"-//(\w+)//DTD\s+(\w+)\s+1.0\s+Transitional//EN"
}x;

# Words modifying the sense of following words.
my(@modifiers) =
  (
   "all",
   "little",
   "m?any",
   "much",
   "not?",
  );

# Word-endings of `interesting' words to use as hyperlink data.
my(@word_ends) =
  (
   "[ae]nts?",
   "[bnrv]als?",
   "[cd]es?",
   "[dlrw]ays?",
   "[glm]e[rs]?",
   "[lmn]ess",
   "[lmn]it(y|ies)",
   "[lmr]ows?",
   "ails?",
   "an",
   "ances?",
   "are",
   "ates?",
   "burg",
   "ea?[lmr]s?",
   "ed",
   "ell",
   "erp",
   "ests?",
   "ich",
   "in[eg]s?",
   "is",
   "ite",
   "izes?",
   "o[br]es?",
   "olm",
   "ould",
   "ous",
   "outs?",
   "oven",
   "sions?",
   "sis",
   "tal",
   "tions?",
   "ups?",
  );

# Common words to use as hyperlink-data.
my(@words) =
  (
   "after",
   "before",
   "are",
   "from",
   "to",
   "have",
   "here",
   "on",
   "over",
   "under",
   "we",
   "you",
   "will",
   "with(out)?",
  );

main();

sub main {
    my ($cgi) = new CGI({});
    my (@cmd_line) = ($0, @ARGV);
    my(@index, $list_index);
    $list_index = 1;
    my($modifiers) = join "|", @modifiers;
    my($word_ends) = join "|", @word_ends;
    my($words) = join "|", @words;
    my($data_pat) =
      "\\b((($modifiers)\\s+)?\\b[-\\w]+($word_ends)|($words))\\b";
    my($heading, $index, $quoted_data, $name, $data, $hstart, $hend, $lws);
    my($index_done) = 0;
    if (! GetOptions(keys(%options)) || $opt_help) {
        Usage(\%options, "Create an indexed version of the HTML input.");
        exit 1;
    }
    $opt_where = "<address>" unless $opt_where;
    $opt_prefix = "" unless $opt_prefix;
    while (<>) {
        #
        # Perform line-oriented actions below.
        #
        # APA: Support XHTML tag <hr/> as well as good old <hr>.
        if (m|<p>This\s+<a(\s+id=\"index\")?\s+name=\"index\"(\s+shape=\"rect\")?>index</a>\s+was\s+generated\s+by|i
            .. m|<hr/?>|i) {
            next;
        }
        if (m|<p><a href=\"\#index\"(\s+shape=\"rect\")?>Goto</a> Index</p>|i) {
            next;
        }
        if ($opt_headline && m|^(\s*).*(<h[1-6][^>]*>)(.*)(</h[1-6]>)|i) {
            if ($index_done) {
                warn "Index has already been written before \"$opt_where\".\n";
            }
            $lws = $1;
            $hstart = $2;
            $heading = $3;
            $hend = $4;
            # Remove HTML-markup (needs more work to handle HTML
            # ATTRIBUTES).
            $_ = $heading;
            $_ =~ s/<[^>]+>//g;
            # Match a word in Heading somewhat meaningful as a
            # hyper-link.  Else use the whole headline data.
            if (m|$data_pat|i) {
                $data = $1;
            } else {
                $data = $heading;
            }
            # Build hopefully unique link-target by using first letter
            # of each word in HEADING.
            # Numbers are made part of the link-target, while
            # white-space is deleted.
            $name = $_;
            #
            # Comply with:
            # "4.10 The elements with 'id' and 'name' attributes"
            # in
            # http://www.w3.org/TR/2000/REC-xhtml1-20000126/#diffs
            # See also:
            # http://www.w3.org/TR/REC-xml#NT-Name
            # I am ignoring
            # http://www.w3.org/TR/REC-xml#NT-CombiningChar
            # and
            # http://www.w3.org/TR/REC-xml#NT-Extender
            # for now.
            #
            # I use the subsets [A-Za-z] for
            # http://www.w3.org/TR/REC-xml#NT-Letter
            # and [0-9] for http://www.w3.org/TR/REC-xml#NT-Digit
            #
            # Also account for "C.8 Fragment Identifiers"
            # in
            # http://www.w3.org/TR/2000/REC-xhtml1-20000126/#guidelines
            # APA: Handle SGML entities as well.  e.g. &szlig;
            #
            # [4]
            # NameChar
            #     ::=
            #         Letter | Digit | '.' | '-' | '_' | ':' | CombiningChar | Extender
            # [5]
            # Name
            #     ::=
            #         (Letter | '_' | ':') (NameChar)*
            # [6]
            # Names
            #     ::=
            #         Name (S Name)*
            # [7]
            # Nmtoken
            #     ::=
            #         (NameChar)+
            $name =~ s/&?([A-Za-z])[A-Za-z&;]+/$1/g;
            # APA: "-" must be first in character class!
            # Remove all characters except our subset of NameChar
            $name =~ s|[^-._:a-zA-Z0-9]||g;
            # Incorporate the link-target into the current line, which
            # is a HEADING.  Create an index-line, containing a
            # hyper-link to this HEADING.
            $index = "$_";
            # Quote regular expression meta characters in headlines!
            $quoted_data = quotemeta $data;
            $index =~ s|$quoted_data|<a href="#$name">$data</a>|;
            # Push the index-line onto the index-stack to be dumped
            # before $opt_where.
            push @index, $index;
            # Re-assemble HEADING.
            $heading = $_;
            $_ = "$opt_prefix$lws$hstart$heading$hend";
            $_ .= "\n$opt_prefix$lws<p><a href=\"\#index\">Goto</a> Index</p>\n";
            # APA: Use name and id attribute to satisfy current and
            # future browsers as well as HTML 4.0 and XHTML 1.0.
            s|$quoted_data|<a id="$name" name="$name">$data</a>|;
        }
        # APA: Using m{}i because pattern contains |.
        if ($opt_list && m{(<(D|O|U)L>)}i) {
            my($list_tag) = $1;
            if ($index_done) {
                warn "Index has already been written before \"$opt_where\".\n";
            }
            s|$list_tag|<p><a href=\"\#index\" NAME="list$list_index">Goto</a> Index</p>\n$list_tag|;
            # push the index-line onto the index-stack to be dumped
            # before $opt_where.
            push @index, "<a href=\"\#list$list_index\">List</a> $list_index";
            # Increment list enumerator.
            $list_index++;
        }
        if (m|$opt_where|i) {
            if ($index_done) {
                warn "Index has already been written before \"$opt_where\".\n";
            }
            print "$opt_prefix<p>This <a id=\"index\" name=\"index\">index</a>";
            print " was generated by ";
            print $cgi->escapeHTML("@cmd_line") . "</p>\n$opt_prefix<ul>\n";
            print "$opt_prefix<li><a href=\"#\">Goto</a> Top</li>\n";
            if ($opt_sort) {
                @index = sort byText @index;
            }
            for (@index) {
                print "$opt_prefix<li>$_</li>\n";
            }
            print "$opt_prefix</ul>\n$opt_prefix<hr>\n";
            $index_done = 1;
        }
        print;
        if (eof) {
            close (ARGV);
        }
    }
}

sub byText {
    my ($a_key) = $a;
    my ($b_key) = $b;
    # Good enough for now, but not smart enough to remove all HTML
    # tags correctly.
    $a_key =~ s/<[^>]+>//;
    $b_key =~ s/<[^>]+>//;
    $a_key cmp $b_key;
}
