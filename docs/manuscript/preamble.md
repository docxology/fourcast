# LaTeX preamble

```latex
\usepackage{graphicx}
\usepackage{booktabs}
\usepackage{longtable}
\usepackage{array}
\usepackage{geometry}
\geometry{margin=0.78in,includefoot}
\usepackage{listings}
\usepackage{amsmath,amsthm}
\newtheorem{theorem}{Theorem}
\newtheorem{remark}{Remark}
\newtheorem{example}{Example}
\usepackage{microtype}
\setcounter{tocdepth}{1}
\AddToHook{env/titlepage/after}{\setcounter{page}{2}}
\AtBeginDocument{\pagestyle{empty}}
\AddToHook{cmd/tableofcontents/before}{\pagestyle{fancy}}
\AddToHook{cmd/tableofcontents/before}{\begingroup\linespread{0.94}\small\setlength{\parskip}{0pt}}
\AddToHook{cmd/tableofcontents/after}{\endgroup}
\renewcommand{\floatpagefraction}{.79}
\renewcommand{\topfraction}{.84}
\renewcommand{\textfraction}{.12}
\usepackage{xcolor}
\definecolor{Signal}{HTML}{992A20}
\AddToHook{env/titlepage/end}{%
  \par\centering\sffamily\small
  \textbf{Expanded draft · December 16, 2026}\enspace Earlier edition · \href{https://doi.org/10.5281/zenodo.25259003}{doi.org/10.5281/zenodo.25259003}\par
  \textbf{SynthOBS in rehearsal}\enspace Solar wind on Program, Gateway in Preview\par
  \vspace{0.6em}\textcolor{Signal}{Working paper\enspace\textbullet\enspace \href{https://creativecommons.org/licenses/by/4.0/}{CC BY 4.0}\enspace\textbullet\enspace \href{https://github.com/docxology/fourcast}{github.com/docxology/fourcast}}\par}
\usepackage{needspace}
\AddToHook{cmd/subsection/before}{\Needspace{6\baselineskip}}
\usepackage{caption}
\captionsetup{font={small,sf},labelfont={bf,color=Signal},labelsep=period,justification=raggedright,singlelinecheck=false}
\AtBeginDocument{\hypersetup{linkcolor=Signal,citecolor=Signal,urlcolor=Signal}}
\usepackage{fancyhdr}
\pagestyle{fancy}
\fancyhf{}
\fancyhead[L]{\small\sffamily\bfseries\textcolor{Signal}{FourCast}}
\fancyhead[R]{\small\sffamily Evidence in live production}
\fancyfoot[R]{\small\sffamily\thepage}
\setlength{\headheight}{15pt}
\setlength{\emergencystretch}{2em}
\setlength{\parindent}{0pt}
\setlength{\parskip}{5pt}
\renewcommand{\arraystretch}{1.17}
\widowpenalty=10000
\clubpenalty=10000
```
