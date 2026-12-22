% Serif, centred name, small-caps headings with a rule.
\NeedsTeXFormat{LaTeX2e}
\ProvidesClass{cv-classic}[2026/12/22 Classic CV style]
\newcommand*{\cv@paper}{a4paper}
\DeclareOption{letterpaper}{\renewcommand*{\cv@paper}{letterpaper}}
\DeclareOption*{\PassOptionsToClass{\CurrentOption}{article}}
\ProcessOptions\relax
\LoadClass[10pt]{article}
\RequirePackage{iftex}
\ifPDFTeX
  \RequirePackage[T1]{fontenc}
  \RequirePackage[utf8]{inputenc}
  \RequirePackage{lmodern}
\fi
\RequirePackage[shorthands=off]{babel}
\RequirePackage[\cv@paper,hmargin=1.8cm,top=1.5cm,bottom=1.4cm]{geometry}
\RequirePackage{titlesec,enumitem,needspace,microtype}
\RequirePackage[hidelinks]{hyperref}
\RequirePackage{cv-common}

\pagestyle{empty}
\setlength{\parindent}{0pt}
\raggedbottom
\setlength{\emergencystretch}{2em}
\titleformat{\section}{\large\scshape\raggedright}{}{0pt}{}[{\vspace{1pt}\titlerule}]
\titlespacing*{\section}{0pt}{9pt}{5pt}
\newlist{cvlist}{itemize}{1}
\setlist[cvlist]{label=\textbullet,leftmargin=1.3em,topsep=2pt,itemsep=1pt,parsep=0pt}

\newcommand{\makecvheader}{%
  \begin{center}
    {\LARGE\bfseries\cv@name\par}\vspace{3pt}
    \ifcsempty{cv@headline}{}{\cv@headline\par}
    \cv@personal\par
    \cv@ifonline{\cv@online\par}
  \end{center}\vspace{-8pt}}
\newcommand{\cvsection}[1]{\section*{#1}}
\newcommand{\cvtext}[1]{#1\par}
% \cventry{title}{dates}{organisation}{place}; the last two may be empty.
\newcommand{\cventry}[4]{%
  \par\needspace{5\baselineskip}\addvspace{5pt}%
  \textbf{#1}\hfill #2\par
  \ifblank{#3#4}{}{\textit{#3}\hfill\textit{#4}\par}}
\newcommand{\cvtech}[2]{{\itshape\textbf{#1:} #2\par}}
\newcommand{\cvskill}[2]{\textbf{#1:} #2\par}
