"""
Builds report/report.tex from report/report.md, the assembled text of the report.

    python scripts/build_report_tex.py          # report/report.md -> report/report.tex

Compile with XeLaTeX or LuaLaTeX (fontspec and unicode-math: the text keeps Greek letters and symbols as
Unicode), for example `xelatex report.tex` twice inside report/, or with tectonic. Fonts: Libertinus Serif,
Sans, Mono and Math, all in TeX Live.

The converter covers the Markdown the report uses: headings, paragraphs, bold and italic, inline code,
fenced code blocks, pipe tables, bullet and numbered lists, images followed by a "**Figure Fk.**" caption
paragraph, and the title block. Variables written with an underscore (J_c, N_ch, Γ_book) are set as math;
a few display formulas are replaced by hand-written LaTeX in DISPLAY.
"""
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, 'report', 'report.md')
OUT = os.path.join(ROOT, 'report', 'report.tex')

PREAMBLE = r'''\documentclass[11pt,a4paper]{article}
\usepackage[a4paper,margin=2.5cm]{geometry}
\usepackage{fontspec}
\usepackage{unicode-math}
\setmainfont{LibertinusSerif}[Extension=.otf, UprightFont=*-Regular, BoldFont=*-Semibold,
  ItalicFont=*-Italic, BoldItalicFont=*-SemiboldItalic]
\setsansfont{LibertinusSans}[Extension=.otf, UprightFont=*-Regular, BoldFont=*-Bold, ItalicFont=*-Italic]
\setmonofont{LibertinusMono}[Extension=.otf, UprightFont=*-Regular, Scale=MatchLowercase]
\setmathfont{LibertinusMath-Regular.otf}
\usepackage{microtype}
\usepackage{graphicx}
\graphicspath{{figures/}{../docs/}}
\usepackage{booktabs}
\usepackage{xltabular}
\usepackage{array}
\usepackage{fancyvrb}
\usepackage{enumitem}
\setlist{itemsep=2pt, topsep=4pt}
\usepackage[font=small, labelfont=bf]{caption}
\renewcommand{\thefigure}{F\arabic{figure}}
\usepackage{titlesec}
\titleformat{\section}{\Large\bfseries\sffamily}{\thesection}{0.8em}{}
\titleformat{\subsection}{\large\bfseries\sffamily}{\thesubsection}{0.8em}{}
\titleformat{\subsubsection}{\normalsize\bfseries\sffamily}{\thesubsubsection}{0.8em}{}
\usepackage[hidelinks]{hyperref}
\usepackage{xurl}
\usepackage{needspace}
\setlength{\parskip}{4pt}
\setlength{\parindent}{0pt}
\emergencystretch=3em
\newcolumntype{Y}{>{\raggedright\arraybackslash}X}
\begin{document}
'''

TITLE = r'''\pagenumbering{alph}
\begin{titlepage}
\centering
\vspace*{3cm}
{\sffamily\bfseries\Huge Option hedging as a hidden coupling\par}
\vspace{0.8cm}
{\Large How the gamma of option dealers changes the herding transition\\ in an agent-based market\par}
\vspace{2cm}
{\large Alexandra Doroshenko \quad Semen Burlakov \quad Gleb Nazarov\par}
\vspace{1cm}
Financial Mathematics, final project\\
HSE University, Faculty of Computer Science\par
\vspace{1cm}
December 2026\par
\vfill
{\small Repository: \url{https://github.com/sasdoroshenko-cell/gamma-herding-abm}\par}
\end{titlepage}
\pagenumbering{roman}
{\small\enlargethispage{2\baselineskip}\tableofcontents}
\clearpage
\pagenumbering{arabic}
'''

# Display formulas written by hand: the Markdown line (or line pair) -> LaTeX.
DISPLAY = {
    '  P(optimist → pessimist) = v1·(N_ch/N)·exp(−U),  P(pessimist → optimist) = v1·(N_ch/N)·exp(U),':
        r'\[ P(\text{opt}\to\text{pess}) = v_1\,\frac{N_{\mathrm{ch}}}{N}\,e^{-U},\qquad '
        r'P(\text{pess}\to\text{opt}) = v_1\,\frac{N_{\mathrm{ch}}}{N}\,e^{U}, \]',
    '  U = a1·x + (a2/v1)·(Δp/p) + J·local.':
        r'\[ U = a_1\,x + \frac{a_2}{v_1}\,\frac{\Delta p}{p} + J\cdot\mathrm{local}. \]',
    '  Δ_straddle = e^(−qT)·(2N(d₁) − 1),  Γ_straddle = 2e^(−qT)·φ(d₁)/(pσ√T),\n'
    '  d₁ = [ln(p/K) + (r − q + σ²/2)T]/(σ√T).':
        r'\[ \Delta_{\mathrm{straddle}} = e^{-qT}\bigl(2N(d_1)-1\bigr),\qquad '
        r'\Gamma_{\mathrm{straddle}} = \frac{2e^{-qT}\,\varphi(d_1)}{p\,\sigma\sqrt{T}},\qquad '
        r'd_1 = \frac{\ln(p/K) + (r - q + \sigma^2/2)\,T}{\sigma\sqrt{T}}. \]',
    '`ΔS = [1/(1 + λΓ)] λ ε`, i.e. `M = 1/(1 + λΓ)`.':
        r'\[ \Delta S = \frac{1}{1+\lambda\Gamma}\,\lambda\varepsilon, \qquad\text{i.e.}\qquad '
        r'M = \frac{1}{1+\lambda\Gamma}. \]',
}

FIG_WIDTH = {'F1': 0.85, 'F4': 0.68, 'F5': 0.68, 'F6': 0.72, 'F9': 0.8}   # single-panel figures

SUB = str.maketrans('₀₁₂₃₄₅₆₇₈₉', '0123456789')
SUP = str.maketrans('⁰¹²³⁴⁵⁶⁷⁸⁹⁻', '0123456789-')
MATH_CHARS = '≤≥≈∓±∈⇒→↑↓√×∞≠∑Σ∝'
GREEK = 'αβγδεζηθικλμνξπρστυφχψωΓΔΘΛΞΠΣΦΨΩ'


def esc(s):
    """Escape LaTeX specials in plain text."""
    rep = {'\\': r'\textbackslash{}', '&': r'\&', '%': r'\%', '$': r'\$', '#': r'\#', '_': r'\_',
           '{': r'\{', '}': r'\}', '^': r'\^{}', '~': r'\textasciitilde{}'}
    return ''.join(rep.get(c, c) for c in s)


def esc_code(s):
    """Inline code: escaped, breakable after / . _, Greek letters taken from the math font."""
    s = esc(s).replace('/', r'/\allowbreak{}').replace('.', r'.\allowbreak{}').replace(r'\_', r'\_\allowbreak{}')
    s = s.replace('(', r'(\allowbreak{}').replace(',', r',\allowbreak{}')
    return re.sub('[%s]' % (GREEK + re.escape(MATH_CHARS)), lambda m: f'${m.group(0)}$', s)


def is_formula(code):
    if '.py' in code or re.search(r'[a-z]{3,}_[a-z]{2,}', code) or code.startswith(('python', '-')):
        return False
    if re.search(r'[A-Z][a-z]+[A-Z][a-z]+', code):      # CamelCase identifiers are code
        return False
    if re.search(r'[A-Za-z]{4,}\(', code) and not any(c in code for c in GREEK + MATH_CHARS):
        return False                                     # calls such as Fundamentalist(access=1)
    return any(c in code for c in GREEK + MATH_CHARS + '=<>·−') and not re.search(r'[A-Z]{3,}_', code)


def mathify(text):
    """Turn variables, sub/superscripts and math symbols of plain text into LaTeX math; escape the rest."""
    tokens = []

    def keep(tex):
        tokens.append(tex)
        return f'\x00{len(tokens) - 1}\x00'

    def sub_var(m):
        base, sub = m.group(1), m.group(2)
        sub = sub[1:-1] if sub.startswith('{') else sub
        sub = sub.translate(SUB)
        base_tex = r'\mathrm{%s}' % base if len(base) > 1 and base not in ('med',) else base
        if base == 'med':
            base_tex = r'\mathrm{med}'
        sub_tex = r'\mathrm{%s}' % sub if re.fullmatch(r'[A-Za-z]{2,}', sub) else sub
        return keep(f'${base_tex}_{{{sub_tex}}}$')

    text = re.sub(r'\bargmax_(\w)', lambda m: keep(r'$\operatorname{argmax}_{%s}$' % m.group(1)), text)
    text = re.sub(r'(?<![A-Za-z0-9\\])(Var|med|[A-Za-z]|[%s])_(\{[^}]{1,12}\}|[A-Za-z]{1,12}\d*|\d+)(?![\w])' % GREEK,
                  sub_var, text)
    text = re.sub(r'(?<![\w])([A-Za-z%s])([₀-₉]+)' % GREEK,
                  lambda m: keep(f'${m.group(1)}_{{{m.group(2).translate(SUB)}}}$'), text)
    text = re.sub(r'(\d+|[A-Za-z%s])([⁰¹²³⁴⁵⁶⁷⁸⁹⁻]+)' % GREEK,
                  lambda m: keep(f'${m.group(1)}^{{{m.group(2).translate(SUP)}}}$'), text)
    text = re.sub(r'σ√T', lambda m: keep(r'$\sigma\sqrt{T}$'), text)
    text = re.sub('[%s]' % re.escape(MATH_CHARS), lambda m: keep(f'${m.group(0)}$'), text)
    text = re.sub(r'(?<![\w])([%s])(?![\w])' % GREEK, lambda m: keep(f'${m.group(1)}$'), text)
    text = esc(text)
    return re.sub('\x00(\\d+)\x00', lambda m: tokens[int(m.group(1))], text)


def inline(s):
    """Inline Markdown -> LaTeX."""
    spans = []

    def keep(tex):
        spans.append(tex)
        return f'\x01{len(spans) - 1}\x01'

    def code(m):
        c = m.group(1)
        return keep(mathify(c) if is_formula(c) else r'\texttt{%s}' % esc_code(c))

    s = re.sub(r'`([^`]+)`', code, s)
    s = re.sub(r'\[([^\]]+)\]\((https?://[^)]+)\)', lambda m: keep(r'\href{%s}{%s}' % (m.group(2), mathify(m.group(1)))), s)
    s = re.sub(r'\[([^\]]+)\]\(([^)]+)\)', lambda m: m.group(1), s)
    s = re.sub(r'(?<!\()https?://\S+', lambda m: keep(r'\url{%s}' % m.group(0)), s)
    s = s.replace('\\|', '|')
    bold = []
    s = re.sub(r'\*\*(.+?)\*\*', lambda m: keep(r'\textbf{%s}' % inline(m.group(1))), s)
    s = re.sub(r'(?<![\w*])\*(?!\s)(.+?)(?<!\s)\*(?![\w*])', lambda m: keep(r'\emph{%s}' % inline(m.group(1))), s)
    s = mathify(s)
    while '\x01' in s:
        s = re.sub('\x01(\\d+)\x01', lambda m: spans[int(m.group(1))], s)
    return s


def table(lines):
    rows = [[c.strip() for c in re.split(r'(?<!\\)\|', l.strip())[1:-1]] for l in lines]
    head, body = rows[0], rows[2:]
    n = len(head)
    size = r'\small' if n <= 4 else r'\footnotesize'
    # column widths from the content: short columns are set to their natural width, the others share the
    # rest of the line in proportion to their average text length
    plain = lambda c: re.sub(r'[`*\\]', '', c)
    longest = [max(len(plain(r[k])) if k < len(r) else 0 for r in [head] + body) for k in range(n)]
    mean = [sum(len(plain(r[k])) if k < len(r) else 0 for r in body) / max(len(body), 1) for k in range(n)]
    word = [max((len(w) for r in [head] + body if k < len(r) for w in plain(r[k]).split()), default=0)
            for k in range(n)]
    weight = [max(mean[k], 0.35 * longest[k], 2.3 * word[k], 10) for k in range(n)]
    wide = [k for k in range(n) if longest[k] > 16]
    total = sum(weight[k] for k in wide) or 1
    cols = []
    for k in range(n):
        if k in wide:
            h = len(wide) * weight[k] / total
            cols.append(r'>{\hsize=%.2f\hsize\raggedright\arraybackslash}X' % h)
        else:
            cols.append('l')
    spec = '@{}' + ''.join(cols) + '@{}' if wide else '@{}' + 'Y' * n + '@{}'
    out = ['{' + size, r'\begin{xltabular}{\linewidth}{%s}' % spec, r'\toprule',
           ' & '.join(r'\textbf{%s}' % inline(c) for c in head) + r' \\', r'\midrule', r'\endhead',
           r'\bottomrule', r'\endfoot']
    for r in body:
        r = (r + [''] * n)[:n]
        out.append(' & '.join(inline(c) for c in r) + r' \\')
    out += [r'\end{xltabular}', '}']
    return '\n'.join(out)


def lst(lines, numbered, references=False):
    items, cur = [], None
    for l in lines:
        m = re.match(r'^(?:- |\d+\. )(.*)', l)
        if m:
            if cur is not None:
                items.append(cur)
            cur = m.group(1)
        else:
            cur += ' ' + l.strip()
    items.append(cur)
    if references:     # hanging indent, no bullets
        return ('\\begin{list}{}{\\leftmargin=1.5em\\itemindent=-1.5em\\itemsep=3pt}\n'
                + '\n'.join(r'\item ' + inline(i) for i in items) + '\n\\end{list}')
    env = 'enumerate' if numbered else 'itemize'
    return '\\begin{%s}\n' % env + '\n'.join(r'\item ' + inline(i) for i in items) + '\n\\end{%s}' % env


def convert(md):
    for k, v in DISPLAY.items():
        assert k in md, k[:40]
        md = md.replace(k, '\n\n\x02' + v + '\n\n')
    md = re.sub(r'<div class="title-page">.*?</div>\n', '', md, flags=re.S)
    lines = md.split('\n')
    out, i, appendix, in_refs = [PREAMBLE, TITLE], 0, False, False
    while i < len(lines):
        l = lines[i]
        if not l.strip():
            i += 1
            continue
        if l.startswith('\x02'):
            out.append(l[1:])
            i += 1
            continue
        if l.startswith('```'):
            j = i + 1
            while not lines[j].startswith('```'):
                j += 1
            code = '\n'.join(lines[i + 1:j])
            out.append('\\noindent\\begin{minipage}{\\linewidth}\n\\begin{Verbatim}[fontsize=\\footnotesize, frame=lines, framesep=6pt]\n'
                       + code + '\n\\end{Verbatim}\n\\end{minipage}')
            i = j + 1
            continue
        m = re.match(r'^(#+) (.*)', l)
        if m:
            level, title = len(m.group(1)), m.group(2)
            if level == 2 and title.startswith('Appendix'):
                if not appendix:
                    out.append('\\appendix')
                    appendix = True
                title = re.sub(r'^Appendix [A-Z]\. ', '', title)
            title = re.sub(r'^\d+(\.\d+)*\.? ', '', title)
            if level == 2:
                in_refs = title == 'References'
            if level == 2 and title == 'References':
                out.append('\\clearpage\n\\section*{References}\n\\addcontentsline{toc}{section}{References}')
            elif level == 2:
                first = 'Introduction' in title
                out.append(('' if first else '\\clearpage\n') + '\\section{%s}' % inline(title))
            elif level == 3:
                out.append('\\needspace{8\\baselineskip}\n\\subsection{%s}' % inline(title))
            else:
                out.append('\\needspace{6\\baselineskip}\n\\subsubsection*{%s}' % inline(title))
            i += 1
            continue
        if l.startswith('!['):
            path = re.match(r'!\[[^\]]*\]\(([^)]+)\)', l).group(1)
            j = i + 1
            while not lines[j].strip():
                j += 1
            cap = re.sub(r'^\*\*Figure F\d+\.\*\* ', '', lines[j])
            k = j + 1
            while k < len(lines) and lines[k].strip():
                cap += ' ' + lines[k].strip()
                k += 1
            name = os.path.basename(path)
            width = FIG_WIDTH.get(name.split('_')[0], 1.0)
            out.append('\\begin{figure}[htbp]\n\\centering\n\\includegraphics[width=%.2f\\linewidth]{%s}\n'
                       '\\caption{%s}\n\\end{figure}' % (width, name, inline(cap)))
            i = k
            continue
        if l.startswith('|'):
            j = i
            while j < len(lines) and lines[j].startswith('|'):
                j += 1
            out.append(table(lines[i:j]))
            i = j
            continue
        if re.match(r'^(- |\d+\. )', l):
            numbered = bool(re.match(r'^\d+\. ', l))
            j = i + 1
            while j < len(lines) and (re.match(r'^(- |\d+\. )', lines[j]) or lines[j].startswith('  ')) \
                    and lines[j].strip():
                j += 1
            out.append(lst(lines[i:j], numbered, references=in_refs))
            i = j
            continue
        j = i
        para = []
        while j < len(lines) and lines[j].strip() and not re.match(r'^(#+ |```|\||!\[|- |\d+\. |\x02)', lines[j]):
            para.append(lines[j].strip())
            j += 1
        text = inline(' '.join(para))
        if para and para[0].startswith('**Algorithm'):     # keep the label with its code block
            text = '\\needspace{18\\baselineskip}\n' + text
        out.append(text)
        i = j
    out.append('\\end{document}')
    return '\n\n'.join(out) + '\n'


def main():
    tex = convert(open(SRC, encoding='utf-8').read())
    open(OUT, 'w', encoding='utf-8').write(tex)
    print(f'written {os.path.relpath(OUT, ROOT)} ({len(tex.splitlines())} lines)')


if __name__ == '__main__':
    main()
