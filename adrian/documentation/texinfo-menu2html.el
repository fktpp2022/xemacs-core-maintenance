# entry = $2
# file = $4
# node = $5
# descrtiption = $7

On 2003-10-18 I used following query-replace-regexp to update
xemacsweb\Documentation\packages\html\index.content
via ediff from a buffer replacing inside a *info* buffer -- Adrian.


^\*\ \(\([^:]+\):\s-*\)?\((\([^)]+\))\)?\([^:,.	]+\)?\([:,. 	]+\(.+\(
[ 	]+.+\)*\)\)?


    <tr>
      <td valign="top" nowrap="nowrap">* \2: (<a href="\4.html">\4</a>).</td>
      <td>\7</td>
    </tr>

Improved on 2004-02-14 to this:
(query-replace-regexp "^\\*\\ \\(\\([^:]+\\):\\s-*\\)?\\((\\([^)]+\\))\\)?\\([^:,.	]+\\)?\\([:,. 	]+\\(.+\\(\n[ 	]+.+\\)*\\)\\)?" "    <tr>\n      <td valign=\"top\" nowrap=\"nowrap\">* \\2: (<a href=\"\\4.html\">\\4</a>).</td>\n      <td>\\7</td>\n    </tr>\n" nil)

The resulting records are best sorted (with sort-fold-case set t) as follows:

(sort-regexp-fields nil "\n    <tr>\n      <td valign=\"top\" nowrap=\"nowrap\">\\*.*<a href=.+>\\(.+\\)</a>.*</td>\n      <td>.+</td>\n    </tr>\n" "\\1" (point) (point-max))
