% 论文模板。保留原版 format.cls (2017/09/16 v2.6) 的章节与旧封面接口。
\NeedsTeXFormat{LaTeX2e}[2022-11-01]
\ProvidesClass{format}[2026/12/21 v2.1 Chinese mathematical modeling paper]
\newif\if@mcm@bwprint\@mcm@bwprintfalse
\newif\if@mcm@preface\@mcm@prefacetrue
\newcommand\mcm@tokens@keywords{}
\newcommand*\mcm@tokens@tihao{}
\newcommand*\mcm@tokens@baominghao{}
\newcommand*\mcm@tokens@schoolname{}
\newcommand*\mcm@tokens@membera{}
\newcommand*\mcm@tokens@memberb{}
\newcommand*\mcm@tokens@memberc{}
\newcommand*\mcm@tokens@supervisor{}
\newcommand*\mcm@tokens@yearinput{}
\newcommand*\mcm@tokens@monthinput{}
\newcommand*\mcm@tokens@dayinput{}
\DeclareOption{colorprint}{\@mcm@bwprintfalse}
\DeclareOption{bwprint}{\@mcm@bwprinttrue}
\DeclareOption{withoutpreface}{\@mcm@prefacefalse}
\DeclareOption*{\PassOptionsToClass{\CurrentOption}{article}}
%% Executing of Options
\ExecuteOptions{colorprint}
\ProcessOptions\relax
%% Loading Class
\LoadClass[a4paper,12pt]{article}

\RequirePackage{iftex}
\RequireXeTeX
\RequirePackage{fontspec}
\RequirePackage{amsmath}
\RequirePackage{unicode-math}
\RequirePackage{etoolbox,calc,graphicx,float}
\RequirePackage{array,booktabs,longtable,tabularx,multirow,bigstrut,bigdelim}
\RequirePackage{titlesec,titletoc,indentfirst,enumitem,needspace}
\IfFileExists{placeins.sty}{\RequirePackage{placeins}}{\providecommand{\FloatBarrier}{}}
\RequirePackage{xcolor,tikz}
\usetikzlibrary{arrows.meta,positioning}
\RequirePackage[framemethod=TikZ]{mdframed}
\RequirePackage{listings,caption,subcaption}
\RequirePackage{url,cprotect,appendix}
\RequirePackage[a4paper,margin=25mm,footskip=12mm,nohead]{geometry}
\input{style/fonts.tex}
\RequirePackage[unicode,bookmarksnumbered,bookmarksopen,hidelinks,plainpages=false]{hyperref}
\RequirePackage[nameinlink,noabbrev]{cleveref}
\if@mcm@bwprint\else
  \hypersetup{colorlinks,linkcolor=blue!50!black,citecolor=green!35!black,urlcolor=blue!55!black}
\fi

\newcommand*{\mcm@cap@definition}{定义}
\newcommand*{\mcm@cap@theorem}{定理}
\newcommand*{\mcm@cap@lemma}{引理}
\newcommand*{\mcm@cap@corollary}{推论}
\newcommand*{\mcm@cap@assumption}{假设}
\newcommand*{\mcm@cap@conjecture}{猜想}
\newcommand*{\mcm@cap@axiom}{公理}
\newcommand*{\mcm@cap@principle}{定律}
\newcommand*{\mcm@cap@problem}{问题}
\newcommand*{\mcm@cap@example}{例}
\newcommand*{\mcm@cap@proof}{证明}
\newcommand*{\mcm@cap@solution}{解}
 %%%  中文标题名称
\newcommand*{\mcm@cap@contentsname}{目录}
\newcommand*{\mcm@cap@listfigurename}{插图清单}
\newcommand*{\mcm@cap@listtablename}{附表清单}
\newcommand*{\mcm@cap@refname}{参考文献}
\newcommand*{\mcm@cap@indexname}{索引}
\newcommand*{\mcm@cap@figurename}{图}
\newcommand*{\mcm@cap@tablename}{表}
\newcommand*{\mcm@cap@appendixname}{附录}
\newcommand*{\mcm@cap@abstractname}{摘要}
 %%%  中文关键字
\newcommand*{\mcm@cap@keywordsname}{关键词}
% 中文标题名称设置
\renewcommand\contentsname{\mcm@cap@contentsname}
\renewcommand\listfigurename{\mcm@cap@listfigurename}
\renewcommand\listtablename{\mcm@cap@listtablename}
\renewcommand\refname{\mcm@cap@refname}
\renewcommand\indexname{\mcm@cap@indexname}
\renewcommand\figurename{\mcm@cap@figurename}
\renewcommand\tablename{\mcm@cap@tablename}
\renewcommand\appendixname{\mcm@cap@appendixname}
\renewcommand\abstractname{\mcm@cap@abstractname}
\newtheorem{definition}{\mcm@cap@definition}
\newtheorem{theorem}{\mcm@cap@theorem}
\newtheorem{lemma}{\mcm@cap@lemma}
\newtheorem{corollary}{\mcm@cap@corollary}
\newtheorem{assumption}{\mcm@cap@assumption}
\newtheorem{conjecture}{\mcm@cap@conjecture}
\newtheorem{axiom}{\mcm@cap@axiom}
\newtheorem{principle}{\mcm@cap@principle}
\newtheorem{problem}{\mcm@cap@problem}
\newtheorem{example}{\mcm@cap@example}
\newtheorem{proof}{\mcm@cap@proof}
\newtheorem{solution}{\mcm@cap@solution}

% 参数分别集中在这三个文件。正文分章文件里不用改全局格式。
\input{style/layout.tex}
\input{style/equations.tex}
\input{style/objects.tex}

% 旧版封面开关与信息填写接口。默认入口显式指定 withoutpreface。
\newcommand*\tihao[1]{%
	\renewcommand{\mcm@tokens@tihao}{#1}}
\newcommand*\baominghao[1]{%
	\renewcommand{\mcm@tokens@baominghao}{#1}}
\newcommand*\schoolname[1]{%
	\renewcommand{\mcm@tokens@schoolname}{#1}}
\newcommand*\membera[1]{%
	\renewcommand{\mcm@tokens@membera}{#1}}
\newcommand*\memberb[1]{%
	\renewcommand{\mcm@tokens@memberb}{#1}}
\newcommand*\memberc[1]{%
	\renewcommand{\mcm@tokens@memberc}{#1}}
\newcommand*\supervisor[1]{%
	\renewcommand{\mcm@tokens@supervisor}{#1}}
\newcommand*\yearinput[1]{%
	\renewcommand{\mcm@tokens@yearinput}{#1}}
\newcommand*\monthinput[1]{%
	\renewcommand{\mcm@tokens@monthinput}{#1}}
\newcommand*\dayinput[1]{%
	\renewcommand{\mcm@tokens@dayinput}{#1}}
\if@mcm@preface
  \RequirePackage[normalem]{ulem}
  \input{style/legacy-front.tex}
\else
  \renewcommand{\maketitle}{\mcm@printtitle}
\fi

% 题目只填写一次。前置页可选目录，且页码策略与目录联动。
\newif\ifShowTOC
\ShowTOCtrue
\newcommand{\PaperFront}[1]{%
  \hypersetup{pdftitle={\@title},pdfauthor={}}%
  \ifShowTOC\pagenumbering{Roman}\else\pagenumbering{arabic}\fi
  \pdfbookmark[1]{摘要}{mcm.abstract}%
  \maketitle
  \input{#1}\par\clearpage
  \ifShowTOC
    \pdfbookmark[1]{目录}{mcm.contents}%
    \tableofcontents\clearpage
    \pagenumbering{arabic}%
  \fi}
% 占位标记统一使用 \FillIn，方便全局检索和交稿前扫描。
\DeclareRobustCommand{\FillIn}[1]{\textcolor{black!65}{〔#1〕}}
\pdfstringdefDisableCommands{\def\FillIn#1{#1}\def\hspace#1{}}
\endinput
