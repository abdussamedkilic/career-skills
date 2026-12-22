% Two columns in the 2013 Europass look, built on the europasscv class.
\NeedsTeXFormat{LaTeX2e}
\ProvidesClass{cv-europass}[2026/12/22 Europass-like CV style]
\DeclareOption*{\PassOptionsToClass{\CurrentOption}{europasscv}}
\ProcessOptions\relax
% europasscv finds its font by name, which fails where fonts are not installed
% system-wide (Tectonic). Point it to the font files as soon as fontspec is loaded.
\AddToHook{package/fontspec/after}{%
  \defaultfontfeatures[TeX Gyre Heros]{Extension=.otf,UprightFont=texgyreheros-regular,
    BoldFont=texgyreheros-bold,ItalicFont=texgyreheros-italic,
    BoldItalicFont=texgyreheros-bolditalic}}
\LoadClass[a4paper,nologo,notitle]{europasscv}
\RequirePackage[shorthands=off]{babel}
\RequirePackage{cv-common}
\ecvfootnote{}

% europasscv sets its own sizes when the document begins, so change them after that.
\AfterEndPreamble{%
  \ecvname{\cv@name}%
  \newgeometry{left=1.4cm,right=1.4cm,top=1.7cm,bottom=1.7cm,footskip=0.8cm}%
  \ecvLeftColumnWidth{38mm}%
  \begin{europasscv}}
\AtEndDocument{\end{europasscv}}

\renewcommand*{\cv@icon}[1]{%
  \raisebox{-1.5pt}{\includegraphics[width=0.34cm]{icons/#1_europass_icon.pdf}}~}
\renewcommand*{\cv@separator}{\quad}
\newcommand{\makecvheader}{%
  \ecvitem{}{{\Large\cv@name}\ifcsempty{cv@headline}{}{\par\vspace{2pt}\cv@headline}%
    \par\vspace{5pt}\cv@personal\cv@ifonline{\par\vspace{3pt}\cv@online}}}
\newcommand{\cvsection}[1]{\ecvsection{#1}}
\newcommand{\cvtext}[1]{\ecvitem{}{#1}}
\newcommand{\cventry}[4]{%
  \ecvtitle{#2}{#1}%
  \ifblank{#3#4}{}{\ecvitem{}{#3\ifblank{#4}{}{\ifblank{#3}{}{, }#4}}}}
% A list never splits across pages here. If a heading is left alone at the bottom of
% a page, put \newpage before it.
\NewDocumentEnvironment{cvlist}{+b}{\ecvitem{}{\begin{ecvitemize}#1\end{ecvitemize}}}{}
\newcommand{\cvtech}[2]{\ecvitem{#1}{#2}}
\newcommand{\cvskill}[2]{\ecvitem{#1}{#2}}
