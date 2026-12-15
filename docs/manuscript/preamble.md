# LaTeX preamble

```latex
\usepackage{graphicx}
\usepackage{booktabs}
\usepackage{longtable}
\usepackage{array}
\usepackage{geometry}
\geometry{margin=0.78in,includefoot}
\usepackage{listings}
\usepackage{amsthm}
\newtheorem{theorem}{Theorem}
\newtheorem{remark}{Remark}
\newtheorem{example}{Example}
\usepackage{microtype}
\setcounter{tocdepth}{2}
\AddToHook{cmd/tableofcontents/before}{\begingroup\linespread{0.94}\small\setlength{\parskip}{0pt}}
\AddToHook{cmd/tableofcontents/after}{\endgroup}
\renewcommand{\floatpagefraction}{.79}
\renewcommand{\topfraction}{.84}
\renewcommand{\textfraction}{.12}
\usepackage{xcolor}
\definecolor{Signal}{HTML}{992A20}
\usepackage{needspace}
\AddToHook{cmd/subsection/before}{\Needspace{13\baselineskip}}
\usepackage{caption}
\captionsetup{font={small,sf},labelfont={bf,color=Signal},labelsep=period,justification=raggedright,singlelinecheck=false}
\AtBeginDocument{\hypersetup{linkcolor=Signal,citecolor=Signal,urlcolor=Signal}}
\usepackage{fancyhdr}
\pagestyle{fancy}
\fancyhf{}
\fancyhead[L]{\small\sffamily\bfseries\textcolor{Signal}{FourCast}}
\fancyhead[R]{\small\sffamily Rehearsal and command verification}
\fancyfoot[L]{\footnotesize\sffamily Daniel Ari Friedman}
\fancyfoot[R]{\small\sffamily\thepage}
\setlength{\headheight}{15pt}
\setlength{\emergencystretch}{2em}
\setlength{\parindent}{0pt}
\setlength{\parskip}{5pt}
\renewcommand{\arraystretch}{1.17}
\widowpenalty=10000
\clubpenalty=10000
```
