:                               # -*-Perl-*-
  eval 'exec perl -w -S $0 ${1+"$@"}' # Portability kludge
  if 0;
#! /usr/local/bin/perl
#
# Adrian Aichner, Teradyne GmbH. Munich, Sat, May. 06 1995.
#
# $Id$
#

# Functionality common to indexing HTML and XML files.
package ML::Indexer;

use strict;

use vars qw(@ISA);
# declare inheritance list
@ISA = qw(Exporter);

BEGIN {
    # define modules used by this one
    # fill in Exporter variables below
    use CGI;
    use Exporter();
    # to see how the specifications are being processed and what is
    # actually being imported into modules.
    # $Exporter::Verbose = 1;
    use vars qw($VERSION @EXPORT @EXPORT_OK %EXPORT_TAGS);
    # $VERSION = 1.00;
    # if using RCS/CVS, this may be preferred
    $VERSION = do { my @r = (q$Revision$ =~ /\d+/g); sprintf "%d."."%02d" x $#r, @r };  	# must be all one line, for MakeMaker
    @EXPORT = qw();
    %EXPORT_TAGS = ( );		# eg: TAG => [ qw!name1 name2! ],
    # your exported package globals go here,
    # as well as any optionally exported functions
    @EXPORT_OK = qw();
}

sub new {
    my $this = $_[0];
    # Permit usage as instance- or class-method.
    my $class = ref($this) || $this;
    my $self = {};
    $self->{'cmd_line'} = $_[1]->{'cmd_line'};
    $self->{'prefix'} = $_[1]->{'prefix'};
    $self->{'where'} = $_[1]->{'where'};
    $self->{'headline_index'} = [];
    $self->{'index_done'} = 0;
    $self->{'list_index'} = 1;
    # Words modifying the sense of following words.
    my $modifiers = join "|", (
                               "all",
                               "little",
                               "m?any",
                               "much",
                               "not?",
                              );
    # Word-endings of `interesting' words to use as hyperlink data.
    my $word_ends = join "|", (
                               "[ae]nts?",
                               "[aeiou][nr]ds?",
                               "[bnrv]als?",
                               "[cd]es?",
                               "[dlrw]ays?",
                               "[glmv]e[rs]?",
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
    my $words = join "|", (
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
                           "with(out)?"
                          );
    $self->{data_pat} =
      "\\b((($modifiers)\\s+)?\\b[-\\w]+($word_ends)|($words))\\b";
    bless $self, $class;
    return $self;
}

sub skip_index {
    my $self = $_[0];
    # Old index intro up to 1.50.
    if (m|<p>This\s+<a(\s+id=\"index\")?\s+name=\"index\"(\s+shape=\"rect\")?>index</a>\s+was\s+generated\s+by|i
        .. m|<hr\s*/?>|i) {
        return 1;
    }
    # New index intro as of 1.51.
    if (m|<h1 id=\"index\">Document Index</h1>|i
        .. m|<hr\s*/?>|i) {
        return 1;
    }
    if (m|<p><a href=\"\#index\"(\s+shape=\"rect\")?>Goto</a> Index</p>|i) {
        return 1;
    }
    return 0;
}

sub collect_headlines {
    my $self = $_[0];
    #
    my($heading, $index, $quoted_data, $name, $data, $hstart, $hend, $lws);
    my $prefix = $self->get_prefix();
    my $data_pat = $self->data_pat();
    if (m|^(\s*).*(<h[1-6][^>]*>)(.*)(</h[1-6]>)|i) {
        if ($self->index_done()) {
            warn "Index has already been written before \""
              . $self->{'where'}
                . "\".\n";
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
        $self->add_to_index($index);
        # Re-assemble HEADING.
        $heading = $_;
        $_ = "$prefix$lws$hstart$heading$hend";
        $_ .= "\n$prefix$lws<p><a href=\"\#index\">Goto</a> Index</p>\n";
        # APA: Use name and id attribute to satisfy current and
        # future browsers as well as HTML 4.0 and XHTML 1.0.
        s|$quoted_data|<a id="$name" name="$name">$data</a>|;
    }
}

sub collect_lists {
    my $self = $_[0];
    #
    my $list_index = $self->{'list_index'};
    # APA: Using m{}i because pattern contains |.
    if ($self->list() && m{(<(D|O|U)L>)}i) {
        my($list_tag) = $1;
        if ($self->index_done()) {
            warn "Index has already been written before \""
              . $self->{'where'}
                . "\".\n";
        }
        s|$list_tag|<p><a href=\"\#index\" name="list$list_index">Goto</a> Index</p>\n$list_tag|;
        # push the index-line onto the index-stack to be dumped
        # before $opt_where.
        $self->add_to_index("<a href=\"\#list$list_index\">List</a> $list_index");
        # Increment list enumerator.
        $self->{'list_index'}++;
    }
}

sub index_done {
    my $self = $_[0];
    #
    return $self->{index_done};
}

sub add_to_index {
    my $self = $_[0];
    my $index = $_[1];
    #
    push @{$self->{index}}, $index;
}

sub data_pat {
    my $self = $_[0];
    #
    return $self->{data_pat};
}

sub get_cmd_line {
    my $self = $_[0];
    #
    return @{$self->{cmd_line}};
}

sub get_index {
    my $self = $_[0];
    #
    return @{$self->{index}};
}

sub get_prefix {
    my $self = $_[0];
    #
    return $self->{prefix};
}

sub get_sort {
    my $self = $_[0];
    #
    return $self->{sort};
}

sub get_where {
    my $self = $_[0];
    #
    return $self->{where};
}

sub insert_index {
    my $self = $_[0];
    #
    my ($cgi) = new CGI({});
    my @index = $self->get_index();
    my $prefix = $self->get_prefix();
    my $sort = $self->get_sort();
    my $where = $self->get_where();
    my @cmd_line = $self->get_cmd_line();
    if (m|$where|i) {
        if ($self->index_done()) {
            warn "Index has already been written before \"$where\".\n";
        }
        print "$prefix    <h1 id=\"index\">Document Index</h1>\n";
        print "$prefix    <!-- This index";
        print " was generated by ";
        my $cmd_line = "@cmd_line";
        # See http://www.xml.com/axml/target.html#sec-comments
        my @cmd_line_escaped = map {
            sprintf("'$_'", $_);
        } @cmd_line;
        print "@cmd_line_escaped" . " -->\n$prefix    <ul>\n";
        print "$prefix      <li><a href=\"#\">Goto</a> Top</li>\n";
        if ($sort) {
            @index = sort byText @index;
        }
        for (@index) {
            print "$prefix      <li>$_</li>\n";
        }
        print "$prefix    </ul>\n$prefix    <hr>\n";
        $self->{index_done} = 1;
    }
}

# Functionality specific to indexing HMTL files.
package HTML::Indexer;

use strict;

use vars qw(@ISA);
# declare inheritance list
@ISA = qw(Exporter ML::Indexer);

BEGIN {
    # define modules used by this one
    # use ML::Indexer;
    # fill in Exporter variables below
    use Exporter();
    # to see how the specifications are being processed and what is
    # actually being imported into modules.
    # $Exporter::Verbose = 1;
    use vars qw($VERSION @EXPORT @EXPORT_OK %EXPORT_TAGS);
    # $VERSION = 1.00;
    # if using RCS/CVS, this may be preferred
    $VERSION = do { my @r = (q$Revision$ =~ /\d+/g); sprintf "%d."."%02d" x $#r, @r };  	# must be all one line, for MakeMaker
    @EXPORT = qw();
    %EXPORT_TAGS = ( );		# eg: TAG => [ qw!name1 name2! ],
    # your exported package globals go here,
    # as well as any optionally exported functions
    @EXPORT_OK = qw();
}

sub new {
    my $this = $_[0];
    # Permit usage as instance- or class-method.
    my $class = ref($this) || $this;
    my $self = $class->SUPER::new($_[1]);
    return $self;
}

# Functionality specific to indexing XHTML files.
package XHTML::Indexer;

use strict;

use vars qw(@ISA);
# declare inheritance list
@ISA = qw(Exporter ML::Indexer);

BEGIN {
    # define modules used by this one
    # use ML::Indexer;
    # fill in Exporter variables below
    use Exporter();
    # to see how the specifications are being processed and what is
    # actually being imported into modules.
    # $Exporter::Verbose = 1;
    use vars qw($VERSION @EXPORT @EXPORT_OK %EXPORT_TAGS);
    # $VERSION = 1.00;
    # if using RCS/CVS, this may be preferred
    $VERSION = do { my @r = (q$Revision$ =~ /\d+/g); sprintf "%d."."%02d" x $#r, @r };  	# must be all one line, for MakeMaker
    @EXPORT = qw();
    %EXPORT_TAGS = ( );		# eg: TAG => [ qw!name1 name2! ],
    # your exported package globals go here,
    # as well as any optionally exported functions
    @EXPORT_OK = qw();
}

sub new {
    my $this = $_[0];
    # Permit usage as instance- or class-method.
    my $class = ref($this) || $this;
    my $self = $class->SUPER::new($_[1]);
    return $self;
}

# Modified copy of ML::Indexer class
sub collect_headlines {
    my $self = $_[0];
    #
    my($heading, $index, $quoted_data, $name, $data, $hstart, $hend, $lws);
    my $prefix = $self->get_prefix();
    my $data_pat = $self->data_pat();
    if (m|^(\s*).*(<h[1-6][^>]*>)(.*)(</h[1-6]>)|i) {
        if ($self->index_done()) {
            warn "Index has already been written before \""
              . $self->{'where'}
                . "\".\n";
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
        $self->add_to_index($index);
        # Re-assemble HEADING.
        $heading = $_;
        $_ = "$prefix$lws$hstart$heading$hend";
        $_ .= "\n$prefix$lws<p><a href=\"\#index\">Goto</a> Index</p>\n";
        # APA: Use name and id attribute to satisfy current and
        # future browsers as well as HTML 4.0 and XHTML 1.0.
        s|$quoted_data|<a id="$name" name="$name">$data</a>|;
    }
}

sub insert_index {
    my $self = $_[0];
    #
    my ($cgi) = new CGI({});
    my @index = $self->get_index();
    my $prefix = $self->get_prefix();
    my $sort = $self->get_sort();
    my $where = $self->get_where();
    my @cmd_line = $self->get_cmd_line();
    if (m|$where|i) {
        if ($self->index_done()) {
            warn "Index has already been written before \"$where\".\n";
        }
        print "$prefix    <h1 id=\"index\">Document Index</h1>\n";
        print "$prefix    <!-- This index";
        print " was generated by ";
        my $cmd_line = $cgi->escapeHTML("@cmd_line");
        # See http://www.xml.com/axml/target.html#sec-comments
        $cmd_line =~ s{-}{&\#45;}g;
        print $cmd_line . " -->\n$prefix    <ul>\n";
        print "$prefix      <li><a href=\"#\">Goto</a> Top</li>\n";
        if ($sort) {
            @index = sort byText @index;
        }
        for (@index) {
            print "$prefix      <li>$_</li>\n";
        }
        print "$prefix    </ul>\n$prefix    <hr/>\n";
        $self->{index_done} = 1;
    }
}

# Functionality specific to indexing XML files.
package XML::Indexer;

use strict;

use vars qw(@ISA);
# declare inheritance list
@ISA = qw(Exporter ML::Indexer);

BEGIN {
    # define modules used by this one
    # use ML::Indexer;
    # fill in Exporter variables below
    use Exporter();
    # to see how the specifications are being processed and what is
    # actually being imported into modules.
    # $Exporter::Verbose = 1;
    use vars qw($VERSION @EXPORT @EXPORT_OK %EXPORT_TAGS);
    # $VERSION = 1.00;
    # if using RCS/CVS, this may be preferred
    $VERSION = do { my @r = (q$Revision$ =~ /\d+/g); sprintf "%d."."%02d" x $#r, @r };  	# must be all one line, for MakeMaker
    @EXPORT = qw();
    %EXPORT_TAGS = ( );		# eg: TAG => [ qw!name1 name2! ],
    # your exported package globals go here,
    # as well as any optionally exported functions
    @EXPORT_OK = qw();
}

sub new {
    my $this = $_[0];
    # Permit usage as instance- or class-method.
    my $class = ref($this) || $this;
    my $self = $class->SUPER::new($_[1]);
    return $self;
}

package main;

use strict;
use Getopt::Long;
use APA::Usage;

my %options = (
               "list" => "Include all HTML Lists in the index.",
               "headline" => "Include all HTML Headings in the index.",
               "help" => "Print this help message only.",
               "prefix=s" => "Prefix every line added by STRING.",
               "sort" => "Sort the index lexically.",
               "where=s" => "REGEXP specifying where to insert index.",
               "dtd=s" => "XML, XHTML, or HTML (default: document DTD or HTML)",
              );

use vars qw(
            $a
            $b
            $opt_dtd
            $opt_headline
            $opt_help
            $opt_list
            $opt_prefix
            $opt_sort
            $opt_where
           );

my $pubid_char_regex = qr{
                          [- \r\na-zA-Z0-9()+,./:=?;!*\#\@\$_%]
                         }x;

my $pubid_literal_regex = qr{
                             (?:
                              \"(?:$pubid_char_regex|\')*\"
                              |
                              \'(?:$pubid_char_regex)*\'
                             )
                            }x;

my $system_literal_regex = qr{
                              (?:\"[^\"]*\"|\'[^\']*\')
                             }x;

my $dtd_regex = qr{
                   # http://www.xml.com/axml/target.html#sec-prolog-dtd
                   # SystemLiteral is optional because it was not
                   # present in HTML 3.2
                   # RootElementType=$1, PubidLiteral=$2, SystemLiteral=$3
                   ^\s*<!DOCTYPE\s+(\w+)\s+PUBLIC\s+($pubid_literal_regex)(?:\s+($system_literal_regex))?
                  }x;

main();

sub main {
    my (@cmd_line) = ($0, @ARGV);
    my @dtd = ();
    my $indexer;
    if (! GetOptions(keys(%options)) || $opt_help) {
        Usage(\%options, "Create an indexed version of the HTML input.");
        exit 1;
    }
    $opt_where = "<address>" unless $opt_where;
    $opt_prefix = "" unless $opt_prefix;
    if (defined $opt_dtd) {
        $indexer = getIndexer($opt_dtd, \@cmd_line);
    }
    while (<>) {
        #
        # Perform line-oriented actions below.
        #
        unless (ref $indexer) {
            if (m|$dtd_regex|i) {
                @dtd = split(/\s+/, $2);
                $indexer = getIndexer($dtd[1], \@cmd_line);
            }
        }
        # APA: If a Markup Language indexer has been instantiated,
        # then use it!
        if (ref $indexer and $indexer->isa('ML::Indexer')) {
            if ($indexer->skip_index() == 1) {
                next;
            }
            if ($opt_headline) {
                $indexer->collect_headlines();
            }
            if ($opt_list) {
                $indexer->collect_lists();
            }
            if (m|$opt_where|i) {
                $indexer->insert_index();
            }
            print;
            if (eof) {
                close (ARGV);
            }
        } else {
            print;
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

sub getIndexer {
    my $dtd = $_[0];
    my $cmd_line_ref = $_[1];
    my $indexer;
  SWITCH: {
        if (uc($dtd) eq "XML") {
            $indexer = XML::Indexer->new({
                                          'cmd_line' => $cmd_line_ref,
                                          'prefix' => $opt_prefix,
                                          'where' => $opt_where,
                                         });
            last SWITCH;
        }
        if (uc($dtd) eq "XHTML") {
            $indexer = XHTML::Indexer->new({
                                            'cmd_line' => $cmd_line_ref,
                                            'prefix' => $opt_prefix,
                                            'where' => $opt_where,
                                           });
            last SWITCH;
        }
        if (uc($dtd) eq "HTML") {
            $indexer = HTML::Indexer->new({
                                           'cmd_line' => $cmd_line_ref,
                                           'prefix' => $opt_prefix,
                                           'where' => $opt_where,
                                          });
            last SWITCH;
        } else {
            die "Could not determine DTD, please add one to document or use -dtd";
            $indexer = ML::Indexer->new();
        }
    }
    return $indexer;
}
