% Sans serif, left-aligned name, one accent colour.
\NeedsTeXFormat{LaTeX2e}
\ProvidesClass{cv-modern}[2026/12/22 Modern CV style]
\newcommand*{\cv@paper}{a4paper}
\DeclareOption{letterpaper}{\renewcommand*{\cv@paper}{letterpaper}}
\DeclareOption*{\PassOptionsToClass{\CurrentOption}{article}}
\ProcessOptions\relax
\LoadClass[10pt]{article}
\RequirePackage{iftex}
\ifPDFTeX
  \RequirePackage[T1]{fontenc}
  \RequirePackage[utf8]{inputenc}
  \RequirePackage{tgheros}
  \renewcommand*{\familydefault}{\sfdefault}
\else
  \RequirePackage{fontspec}
  \setmainfont{texgyreheros}[Extension=.otf,UprightFont=*-regular,BoldFont=*-bold,
    ItalicFont=*-italic,BoldItalicFont=*-bolditalic]
\fi
\RequirePackage[shorthands=off]{babel}
\RequirePackage[\cv@paper,hmargin=1.8cm,top=1.5cm,bottom=1.4cm]{geometry}
\RequirePackage{xcolor,titlesec,enumitem,needspace,microtype}
\RequirePackage[hidelinks]{hyperref}
\RequirePackage{cv-common}

% Change the accent colour here, or in the CV with \definecolor{cvaccent}{HTML}{...}.
\definecolor{cvaccent}{HTML}{1F5673}
\definecolor{cvgray}{HTML}{555555}
\AtBeginDocument{\fontsize{9.5}{12.4}\selectfont}
\pagestyle{empty}
\setlength{\parindent}{0pt}
\raggedbottom
\setlength{\emergencystretch}{2em}
\titleformat{\section}{\large\bfseries\color{cvaccent}\raggedright}{}{0pt}{}%
  [{\vspace{1.5pt}\color{cvaccent}\titlerule[0.8pt]}]
\titlespacing*{\section}{0pt}{10pt}{5pt}
\newlist{cvlist}{itemize}{1}
\setlist[cvlist]{label=\textcolor{cvaccent}{\textbullet},leftmargin=1.2em,topsep=2pt,
  itemsep=1.5pt,parsep=0pt}

\renewcommand*{\cv@separator}{\enspace\textcolor{cvaccent}{\textbullet}\enspace}
\newcommand{\makecvheader}{%
  {\raggedright
   {\fontsize{22}{26}\selectfont\bfseries\color{cvaccent}\cv@name\par}\vspace{1pt}
   \ifcsempty{cv@headline}{}{{\large\color{cvgray}\cv@headline\par}}\vspace{4pt}
   \cv@personal\par
   \cv@ifonline{\cv@online\par}}}
\newcommand{\cvsection}[1]{\section*{#1}}
\newcommand{\cvtext}[1]{#1\par}
\newcommand{\cventry}[4]{%
  \par\needspace{5\baselineskip}\addvspace{6pt}%
  \textbf{#1}\hfill\textcolor{cvgray}{#2}\par
  \ifblank{#3#4}{}{\textcolor{cvaccent}{#3}\hfill\textcolor{cvgray}{#4}\par}}
\newcommand{\cvtech}[2]{\vspace{1pt}{\small\color{cvgray}\textbf{#1:} #2\par}}
\newcommand{\cvskill}[2]{\textbf{#1:} #2\par\vspace{1pt}}
