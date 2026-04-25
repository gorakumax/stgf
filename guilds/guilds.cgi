#!/usr/bin/perl
# ↑サーバに合わせて変更

# #############################################################
# Guilds
# Copyright (C) 2002 コスミー, All rights reserved.
# E-Mail : impulse@kun.ne.jp
# Web : http://www.kosumi.vxx.jp/
# 本スクリプトはフリーウェアです。
# 利用する方は次のURL:http://www.kosumi.vxx.jp/rules.htm
# に記載された利用規定に同意したものと見なします。
# 著作権はコスミーが保有します。
# 本スクリプトを利用した事によるいかなる損害も作者(コスミー)は一切の責任を負いません。
# 質問等はサポート掲示板へ(http://www.kosumi.vxx.jp/support.htm)
# #############################################################

# 以下設定

$ver		= '1.3';

$title		= 'Traders Guilds';	# タイトル
$adps		= '0123';	# 管理人パスワード
$datadir	= 'datadir';	# データディレクトリ名
$method		= 'POST';	# 'POST' or 'GET' ※POST推奨
$home		= 'http://www.alive-inc.net/webgame/galaxy/index.htm';		# ホームページURL
$lockkey	= 2;		# ロックキー（symlink=2,rmdir=1,no=0）※2でダメな場合は1、それでもダメな場合は0
$def_cp		= 1;		# パスワードの暗号化（yes=1,no=0）

$ms_ln		= 300;		# メッセージの長さ上限（半角文字数）
$nm_ln		= 14;		# 入力の長さ上限（ギルド名、登録者名、パスワード）
$limit		= 20;		# 登録ギルド数上限
$del_lim	= 7;		# ギルドの未更新削除（日）
$boad_limit	= 15;		# 各ギルドの伝言板のログ数
$id_dis		= 1;		# ID表示する(yes=1,no=0)
$ip_dis		= 0;		# ID表示をIPにする(yes=1,no=0)

@label		= ('組織名','種別','会長','人数','活動内容・告示');	# 一覧のラベル
$cgiurl		= './guilds.cgi';	# CGIのURL
$lockfile	= './guidlock';		# ロックファイル名

$bgimg		= ''; # 伝言板の背景画像

$body		= '<body bgcolor=#000000 text=#ffffff>'; #ボディタグ
$tblcol = '#000000';		# テーブルの背景色
$bdcol  = '#ffffff';		# ボーダーカラー

# 以下スタイルシート設定
$before	= '#4169e1'; # リンク色(未)
$after	= '#4169e1'; # リンク色(既)
$over	= '#FF0000'; # リンク色(現)
$style = qq|
<STYLE TYPE="text/css">
	<!--
	A:link	{ text-decoration:none;color:$before;font-weight:bold }
	A:visited	{ text-decoration:none;color:$after;font-weight:bold }
	A:hover	{ text-decoration:none;color:$over;font-weight:bold }
	.button	{ border:solid;border-width:1pt 2pt;border-color:#000000;background-color:#ffffff}
	.text		{ border:solid;overflow:visible;border-width:1pt;border-color:#000000;background-color:#ffffff; }
	-->
</STYLE>\n|;
# スタイルシートここまで
$body .= $style;
$body .= qq|<a href="$home" target="_top">ホーム</a>&nbsp;\|&nbsp;<a href="$cgiurl">$title Top</a><br>|;

# 設定ここまで

# ##################################################################
require 'jcode.pl';
&decode;
if ($F{'id'} =~ /\W/)	{ &error('不正な入力です') }
if (!$F{'mode'})		{ &top_view }
else 				{ require 'new.cgi' if $F{'mode'} eq 'make_g' || $F{'mode'} eq 'build_g';
				  &{$F{'mode'}} }
exit;
# ##################################################################

# Sub Top View #
sub top_view {
	&get_alldata;
	&header;
	print qq|<center><img src="../img/st2.gif" border=0>\n|;
	&table('up','80%',1);
	&top_label;
	foreach (@all_line) {
		($g_id,$g_name,$g_kind,$g_pre,$g_num,$g_note) = (split(/<>/))[0,1,4,5,6,8];
		print qq|<tr valign=center><td><table width="100%"><tr valign=center><td><strong><font color=#ffffff>$g_name</font></strong></td>\n|;
		print qq|<td align=right valign=center><br>|;
		&button('見る','g_detail');
		print qq|</td></tr></table></td><td><strong>$g_kind</strong></td>\n|;
		print qq|<td><strong>$g_pre</strong></td><td align=right><strong>$g_num人</strong></td><td><strong>$g_note</strong></td></tr>\n|;
	}
	&table('down');
	print qq|<br><a href="$cgiurl?mode=make_g">ギルド新規設立</a>|;
	print qq|</center>|;
	&footer;
}

# Sub Guild Detail #
sub g_detail {
	&get_guild($F{'id'});
	@member = split(/△/,$g_mem);
	&header;
	print qq|<center><H2><FONT color="#ffffff" size="+3" face="Monotype Corsiva">$title</font></H2>\n|;
	&table('up','80%',1);
	&top_label;
	print qq|<tr><td><strong><font color=#ffffff>$g_name</strong></td><td><strong>$g_kind</strong></td><td align=right><strong>$g_pre</strong></td>|;
	print qq|<td align=right><strong>$g_num人</strong></td><td><table width="100%"><tr><td><strong>$g_note</strong></td>\n|;
	print qq|<td align=right valign=center><br>|;
	&button('変更','chcm_view');
	print qq|</td></tr></table></td></tr>\n|;
	print qq|<tr><td valign=top bgcolor=#000000><strong>メンバー：</strong><br><br>|;
	foreach (@member) {
		($m_name,$m_mail) = split(/,/);
		if ($m_mail) { $m_name = qq|<a href="mailto:$m_mail">$m_name</a>| }
		print qq|$m_name<br>|;
	}
	print qq|</td><td colspan=4 valign=top bgcolor=#000000 $bgimg><strong>伝言板：</strong><br><br>\n|;
	&boad_dis;
	print qq|</tr>|;
	&table('down');
	print qq|<div align=right><form method=$method action=$cgiurl><input type=text name="ps" size=10 maxlength="$nm_ln">\n|;
	print qq|<input type=hidden name="id" value="$g_id"><input type=hidden name="mode" value="g_admin">\n|;
	print qq|<input type=submit value="管理" class=button></form></div>\n|;
	print qq|<a href="$cgiurl">TOP</a><br></center>|;
	&footer;
}

# Sub Boad Display #
sub boad_dis {
	if ($ps_b ne 'show') {
		if (!$F{'psb'}) {
			print qq|<form method=$method action=$cgiurl>\n|;
			print qq|ギルドパスワード：<input type=text name="psb" size="$nm_ln" maxlength="$nm_ln">\n|;
			print qq|<input type=hidden name="id" value="$g_id"><input type=hidden name="mode" value="g_detail">\n|;
			print qq|<input type=submit value="閲覧" class=button></form>\n|;
			return
		}
		&check_bps;
	}
	foreach (@guild_data) { print qq|<hr>$_<br>| }
	print qq|<hr>\n|;
	print qq|<form method=$method action=$cgiurl>名前：<input type=text name="nm" size="$nm_ln" maxlength="$nm_ln"><br>内容：<input type=text name="msg" size=50 maxlength="$ms_ln"><br>\n|;
	print qq|<input type=hidden name="id" value="$g_id"><input type=hidden name="mode" value="boad">\n|;
	print qq|<input type=submit value="書き込む" class=button><input type=hidden name="psb" value="$F{'psb'}"></form>\n|;
}

# Sub Guild Admin #
sub g_admin {
	&get_guild($F{'id'});
	&check_ps;	
	&header;
	print qq|<center><H2><FONT color="#ffffff" size="+3" face="Monotype Corsiva">$title</font></H2><br>\n|;
	print qq|<table><tr><td colspan=2>メンバー管理</td></tr><tr><td>\n|;
	&button('追加','add_view');
	&button('削除','del_view');
	print qq|</td></tr><tr><td>$label[2]の変更</td></tr><tr><td>|;
	&button('変更','chpre_view');
	print qq|</td></tr><tr><td>|;
	&button('記事の削除','art_dis');
	print qq|</td></tr><tr><td>|;
	&button('パスワードの変更','chps_view');
	print qq|</td></tr></table><br><br><form method=$method action=$cgiurl><table><tr><td colspan=2 align=center>ギルド解散</tr></td>\n|;
	print qq|<tr><td align=right>管理パスワード：</td><td><input type=text name="ps" size=10 maxlength="$nm_ln"></td></tr>\n|;
	print qq|<tr><td align=right><input type=submit value="解散" class=button></td></tr></table>\n|;
	print qq|<input type=hidden name="id" value="$F{'id'}"><input type=hidden name="mode" value="break"></form>\n|;
	print qq|<br><a href="$cgiurl">TOP</a><br></center>|;
	&footer;
}

# Sub Break #
sub break {
	&get_guild($F{'id'});
	&check_ps;
	unlink("$datadir\/$g_id\.dat");
	&top_view;
	exit;
}

# Sub Article Display #
sub art_dis {
	&get_guild($F{'id'});
	&header;
	print qq|<center><H2><FONT color="#ffffff" size="+3" face="Monotype Corsiva">$title</font></H2><br>\n|;
	print qq|<H3><strong>記事の削除</strong></H3>\n|;
	print qq|<form method=$method action=$cgiurl>|;
	&table('up','80%','1');
	foreach (0 .. $#guild_data) {
		$check = $_ == 0 ? ' checked' : '';
		print qq|<tr><td><input type=radio name="article" value="$_"$check>\n|;
		print qq|</td><td>$guild_data[$_]</td></tr>\n|;
	}
	&table('down');
	print qq|管理パスワード：<input type=text name="ps" size=10 maxlength="$nm_ln">&nbsp;&nbsp;<input type=submit value="削除" class=button>\n|;
	print qq|<input type=hidden name="id" value="$F{'id'}"><input type=hidden name="mode" value="del_art">\n|;
	print qq|</form><br><a href="$cgiurl">TOP</a><br></center>|;
	&footer;
}
 
# Sub Delete Article #
sub del_art {
	&get_guild($F{'id'});
	&check_ps;
	$check = $guild_data[$F{'article'}];
	$check =~ s/\n//g;
	splice(@guild_data , $F{'article'} , 1);
	&set_guild;
	&header;
	print qq|<br><br><center><strong><font color=#ffffff>$check</font></strong>|;
	print qq|<br>を削除しました。よろしいですか？\n|;
	&button('はい','art_dis');
	print <<BTN;
<form method=$method action=$cgiurl>
<input type=hidden name="mode" value="rewrite">
<input type=hidden name="id" value="$g_id">
<input type=hidden name="ps" value="$F{'ps'}">
<input type=hidden name="no" value="$F{'article'}">
<input type=hidden name="deltext" value="$check">
<input type=submit value="いいえ" class=button></form>
BTN
	&footer;
}

# Sub Rewrite #
sub rewrite {
	&get_guild($F{'id'});
	&check_ps;
	pop(@guild_data) if (@guild_data >= $boad_limit);
	splice(@guild_data , $F{'no'} , 0 , "$F{'deltext'}\n");
	&set_guild;
	&art_dis;
}

# Sub Change Pass View #
sub chps_view {
	&header;
	print qq|<center><H2><font color=#ffffff>$title</font></H2><br>\n|;
	print qq|<H3><strong>パスワードの変更</strong></H3>\n|;
	print qq|<form method=$method action=$cgiurl>管理パスワード<br><table><tr><td align=right>旧管理パスワード：</td><td><input type=text name="ps" size=10 maxlength="$nm_ln"></td></tr>\n|;
	print qq|<tr><td align=right>新管理パスワード：</td><td><input type=text name="new_a" size=10 maxlength="$nm_ln"></td></tr>\n|;
	print qq|<tr><td align=right><input type=submit value="変更" class=button></td></tr></table><input type=hidden name="a_b" value="1">\n|;
	print qq|<input type=hidden name="id" value="$F{'id'}"><input type=hidden name="mode" value="set_ps"></form>\n|;
	print qq|<form method=$method action=$cgiurl>ギルドパスワード<br><table><tr><td align=right>管理パスワード：</td><td><input type=text name="ps" size=10 maxlength="$nm_ln"></td></tr>\n|;
	print qq|<tr><td align=right>新ギルドパスワード：</td><td><input type=text name="new_b" size=10 maxlength="$nm_ln"></td></tr>\n|;
	print qq|<tr><td align=right><input type=submit value="変更" class=button></td></tr></table>\n|;
	print qq|<input type=hidden name="id" value="$F{'id'}"><input type=hidden name="mode" value="set_ps"></form>\n|;
	print qq|<br><a href="$cgiurl">TOP</a><br></center>|;
	&footer;
}

# Sub Set Pass #
sub set_ps {
	if ($F{'a_b'} && !$F{'new_a'})  { &error("新管理パスワードを記入してください") }
	if (!$F{'a_b'} && !$F{'new_b'}) { &error("新ギルドパスワードを記入してください") }
	&get_guild($F{'id'});
	&check_ps;
	$ps_a = &set_crypt($F{'new_a'}) if $F{'a_b'};
	$ps_b = &set_crypt($F{'new_b'}) if !$F{'a_b'};
	&set_guild;
	&g_detail;
}

# Sub Change Top View #
sub chpre_view {
	&header;
	print qq|<center><H2><FONT color="#ffffff" size="+3" face="Monotype Corsiva">$title</font></H2><br>\n|;
	print qq|<H3><strong>$label[2]の変更</strong></H3>\n|;
	print qq|<form method=$method action=$cgiurl><table><tr><td align=right>新$label[2]：</td><td><input type=text name="g_pre" size="$nm_ln" maxlength="$nm_ln"></td></tr>\n|;
	print qq|<tr><td align=right>管理パスワード：</td><td><input type=text name="ps" size=10 maxlength="$nm_ln">&nbsp;&nbsp;<input type=submit value="変更" class=button></td></tr></table>\n|;
	print qq|<input type=hidden name="id" value="$F{'id'}"><input type=hidden name="mode" value="set_pre">\n|;
	print qq|</form><br><a href="$cgiurl">TOP</a><br></center>|;
	&footer;
}

# Sub Set Top #
sub set_pre {
	&error("名前は半角$nm_ln文字まで") if length $F{'g_pre'} > $nm_ln;
	&get_guild($F{'id'});
	&check_ps;
	$g_pre = $F{'g_pre'};
	&set_guild;
	&g_detail;
}

# Sub Add View #
sub add_view {
	&header;
	print qq|<center><H2><FONT color="#ffffff" size="+3" face="Monotype Corsiva">$title</font></H2><br>\n|;
	print qq|<H3><strong>メンバーの追加</strong></H3>\n|;
	print qq|<form method=$method action=$cgiurl><table><tr><td align=right>メンバー名：</td><td><input type=text name="m_nm" size="$nm_ln" maxlength="$nm_ln"></td></tr>\n|;
	print qq|<tr><td align=right>Member's Mail：</td><td><input type=text name="m_mail" size="20"></td></tr>\n|;
	print qq|<tr><td align=right>管理パスワード：</td><td><input type=text name="ps" size=10 maxlength="$nm_ln">&nbsp;&nbsp;<input type=submit value="追加" class=button></td></tr></table>\n|;
	print qq|<input type=hidden name="id" value="$F{'id'}"><input type=hidden name="mode" value="add_mem">\n|;
	print qq|</form><br><a href="$cgiurl">TOP</a><br></center>|;
	&footer;
}

# Sub Add Member #
sub add_mem {
	&error("名前がありません") if !$F{'m_nm'};
	&error("名前は半角$nm_ln文字まで") if length $F{'m_nm'} > $nm_ln;
	&error("三角「△」は使用できません") if $F{'m_nm'} =~ /△/;
	&error("半角コロン「:」は使用できません") if $F{'m_nm'} =~ /:/;
	&error("メールの入力が不正です") if  $F{'m_mail'} && $F{'m_mail'} !~ /(.*)\@(.*)\.(.*)/;
	&get_guild($F{'id'});
	&check_ps;
	@member = split(/△/,$g_mem);
	foreach (@member) {
		($m_name) = split(/,/);
		if ($m_name eq $F{'m_nm'}) { &error("既に同じ名前のメンバーがいます") }
	}
	$g_mem = join('△',@member,"$F{'m_nm'},$F{'m_mail'}");
	$g_num++;
	&set_guild;
	&g_detail;
}

# Sub Delete View #
sub del_view {
	&get_guild($F{'id'});
	@member = split(/△/,$g_mem);
	&header;
	print qq|<center><H2><font color=#ffffff>$title</font></H2><br>\n|;
	print qq|<H3><strong>メンバーの削除</strong></H3>\n|;
	print qq|<form method=$method action=$cgiurl><table><tr><td>|;
	foreach (0 .. $#member) {
		($m_name) = split(/,/,$member[$_]);
		$check = $_ == 0 ? ' checked' : '';
		print qq|<input type=radio name="delete" value="$_"$check>$m_name<br>\n|;
	}
	print qq|</td></tr></table>\n|;
	print qq|管理パスワード：<input type=text name="ps" size=10 maxlength="$nm_ln">&nbsp;&nbsp;<input type=submit value="削除" class=button>\n|;
	print qq|<input type=hidden name="id" value="$F{'id'}"><input type=hidden name="mode" value="del_mem">\n|;
	print qq|</form><br><a href="$cgiurl">TOP</a><br></center>|;
	&footer;
}

# Sub Delete Member #
sub del_mem {
	&get_guild($F{'id'});
	&check_ps;
	@member = split(/△/,$g_mem);
	&error("メンバーがいません") if $#member < 0;
	splice(@member , $F{'delete'} , 1);
	$g_mem = join('△',@member);
	$g_num--;
	&set_guild;
	&g_detail;
}

# Sub Change CM View #
sub chcm_view {
	&header;
	print qq|<center><H2><FONT color="#ffffff" size="+3" face="Monotype Corsiva">$title</font></H2><br>\n|;
	print qq|<H3><strong>$label[4]の変更</strong></H3>\n|;
	print qq|<form method=$method action=$cgiurl><textarea name="g_cm" cols=50 rows=4></textarea><br>\n|;
	print qq|パスワード：<input type=text name="ps" size=10 maxlength="$nm_ln">&nbsp;&nbsp;<input type=submit value="OK" class=button>\n|;
	print qq|<input type=hidden name="id" value="$F{'id'}"><input type=hidden name="mode" value="set_cm">\n|;
	print qq|</form><br><a href="$cgiurl">TOP</a><br></center>|;
	&footer;
}

# Sub Set CM #
sub set_cm {
	&error("半角$ms_ln文字まで") if length $F{'g_cm'} > $ms_ln;
	&get_guild($F{'id'});
	&check_ps;
	$g_note = $F{'g_cm'};
	&set_guild;
	&g_detail;
}	

# Sub Check Pass A #
sub check_ps {
	if ($F{'ps'} eq $adps)	    { $error = 1 }
	if (&get_crypt($F{'ps'},$ps_a)) { $error = 1 }
	&error("パスワードが違います") if !$error;
}

# Sub Check Pass B #
sub check_bps {
	if ($F{'psb'} eq $adps)	    { $error = 1 }
	if (&get_crypt($F{'psb'},$ps_b)) { $error = 1 }
	if ($ps_b eq 'show') { $error = 1 }
	&error("パスワードが違います") if !$error;
}

# Sub Get Guild #
sub get_guild {
	@guild_data = &open_dat("$datadir\/$_[0]\.dat");
	$guild_line = shift(@guild_data);
	($g_id,$g_name,$ps_a,$ps_b,$g_kind,$g_pre,$g_num,$g_mem,$g_note) = split(/<>/,$guild_line);
}

# Sub Set Guild #
sub set_guild {
	$guild_line = join('<>',$g_id,$g_name,$ps_a,$ps_b,$g_kind,$g_pre,$g_num,$g_mem,$g_note,"\n");
	unshift(@guild_data,$guild_line);
	&write_dat("$datadir\/$g_id\.dat",@guild_data);
}

# Sub Boad #
sub boad {
	&error("名前がありません") if !$F{'nm'};
	&error("内容がありません") if !$F{'msg'};
	&error("名前は半角$nm_ln文字まで") if length $F{'nm'} > $nm_ln;
	&error("内容は半角$ms_ln文字まで") if length $F{'msg'} > $ms_ln;
	&get_guild($F{'id'});
	&check_bps;
	&get_date if !$date;
	&get_id if $id_dis;
	$add = "$F{'nm'}：$F{'msg'} &nbsp\;&nbsp\; [$wid] &nbsp\; $date\n" if $id_dis;
	$add = "$F{'nm'}：$F{'msg'} &nbsp\;&nbsp\; $date\n" if !$id_dis;
	if ($guild_data[0] eq $add) { &error("二重投稿です") }
	pop(@guild_data) if (@guild_data >= $boad_limit);
	unshift(@guild_data , $add);
	&set_guild;
	&g_detail;
}

# Sub Button #
sub button {
print <<BTN;
<form method=$method action=$cgiurl>
<input type=hidden name="mode" value="$_[1]">
<input type=hidden name="id" value="$g_id">
<input type=submit value="$_[0]" class=button></form>
BTN
}

# Sub Label #
sub top_label {
	print qq|<tr bgcolor=#000000><td align=center width="22%"><strong>$label[0]</strong></td><td align=center width="10%"><strong>$label[1]</strong></td>|;
	print qq|<td align=center width="11%"><strong>$label[2]</strong></td><td align=center width="7%"><strong>$label[3]</strong></td><td align=center width="50%"><strong>$label[4]</strong></td></tr>\n|;
}

# Sub Get Date #
sub get_date {
	($sec,$min,$hour,$day,$month,$year) = localtime;
	$date   = sprintf("%04d\/%02d\/%02d",$year+1900,$month+1,$day);
}

# Sub Get Alldata #
sub get_alldata {
	return if $allgot;
	opendir(DIR,"$datadir") || &error("$datadirというディレクトリが無いかパーミッションが不正です");
	my @all_files = sort grep /\.dat/,readdir(DIR);
	closedir(DIR);
	foreach (@all_files) {
		open(IN,"$datadir\/$_") || &error("データディレクトリの\/$_を開くことができませんでした");
		$line = <IN>;
		push(@all_line,$line);
		close(IN);
	}
	$allgot = 1;
}

# Sub Table #
sub table {
	if($_[0] eq 'up') {
	print qq|<center><table width="$_[1]" border="$_[2]" bgcolor=$tblcol bordercolor=$bdcol cellspacing=0 style="word-break:break-all">\n|;
	}
	if($_[0] eq 'down') {
	print qq|</table></center>\n|;
	}
}

# Sub Header #
sub header {
print <<HEAD;
Content-type: text/html

<html><head>
<meta http-equiv="Content-Type" content="text/html; charset=Shift_JIS">
<title>$title</title>
</head>$body
HEAD
	$headflag = 1;
}

# Sub Footer #
sub footer {
	if ($_[0]) {
		print qq|<br>\n</body>\n</html>\n|;
	}
	else {
	# 著作権表示。絶対に消さないで下さい！
	# ここにリンクを貼る場合、・・・・と同じ行にせず、
	# 必ず改行を行って別行にしてください。
	# 改造者のリンクを貼る場合、改造者の前に必ず「Edit:」をつけること。
	
	print qq|<center><a href="whats.htm" target="_blank" title="ギルド利用法">ギルド利用法について</a><br><br><br>|;
        print qq|<br><center>Guilds for Star Traders <br>\n|;
	print qq|<a href="http://webfactry.tripod.co.jp" target="_blank" title="WebFactry">Edit by:WebFactry</a><br>|;
	print qq|<br><center>ベーススクリプト by\n|;
	print qq|<br><center>Guilds Ver：$ver<br>\n|;
	print qq|<a href="http://www.kosumi.vxx.jp/" target="_blank" title="Guilds・配布元">Net Castle</a>|;
	print qq|</font></center>\n</body>\n</html>\n|;
	}
}

# Sub Error #
sub error {
	&unlock if $locked;
	if (!$headflag) { &header }
print <<ERR;
<center>
<hr width=80%>
<B><font color=#ffffff>$_[0]</font></B>
<hr width=80%>
<form><input type="button" value="戻る" onClick="history.back()" class=button></form>
</center>
ERR
	&footer('no');
	exit;
}

# Sub Lock #
sub lock {
	return if !$lockkey;
	my $try = 5;
	&unlock if (-e $lockfile) && (time - (stat($lockfile))[9] > 60);
	if    ($lockkey == 1) {
		while (!mkdir($lockfile,606)) {
			--$try or &error('ビジーです');
			sleep(1)
		}
	}
	elsif ($lockkey == 2) {
		while (!symlink(".",$lockfile)) {
			--$try or &error('ビジーです');
			sleep(1)
		}
	}
	$locked = 1;
}

# Sub Unlock #
sub unlock {
	if    ($lockkey == 1) { rmdir($lockfile)  }
	elsif ($lockkey == 2) { unlink($lockfile) }
	undef $locked;
}

# Sub Get Cryptogram #
sub get_crypt {
	if (!$def_cp || $_[0] eq 'show') { if ($_[0] eq $_[1]) { return 1 } else { return 0 } }
	my $salt  = substr($_[1],0,2);
	if ($_[1] eq crypt($_[0],$salt))	{ return 1 } else { return 0 }
}

# Sub Set Cryptogram #
sub set_crypt {
	return $_[0] if !$def_cp || $_[0] eq 'show';
	my @char = ('a'..'z', 'A'..'Z', '0'..'9', '.', '/');
	srand($$ | time);
	my $salt = $char[int(rand(@char))] . $char[int(rand(@char))];
	return $crypt = crypt($_[0],$salt);
}

# Sub Get ID #
sub get_id {
	$ad = $ENV{'REMOTE_ADDR'};
	if ($ad eq "") { $ad = $ENV{'REMOTE_HOST'} }
	if ($ip_dis) { $wid = $ad; return }
	@div = split(/\./,$ad);
	my $idft = crypt("$div[0]$div[1]",'0a');
	my $idmt = crypt("$div[2]",'1b');
	my $idf = substr($idft,2,4);
	my $idm = substr($idmt,2,2);
	my $idb = substr($div[3],0,1);
	$wid = "$idf-$idm-$idb";
}

# Sub Open Dat #
sub open_dat {
	open(IN,"$_[0]") || &error("読み込みエラー");
	my(@lines) = <IN>;
	close(IN);
	return @lines;
}

# Sub Write Dat #
sub write_dat {
	&lock;
	open(OUT,">$_[0]") || &error("書き込みエラー");
	shift(@_);
	print OUT @_;
	close(OUT);
	&unlock;
}

# Sub Decode #
sub decode {
	if ($ENV{'REQUEST_METHOD'} eq "POST") {
		read(STDIN, $buffer, $ENV{'CONTENT_LENGTH'});
		@pairs = split(/&/, $buffer);
	} else { @pairs = split(/&/, $ENV{'QUERY_STRING'}); }

	foreach (@pairs) {
		($name, $value) = split(/=/);
		$name =~ tr/+/ /;
		$name =~ s/%([a-fA-F0-9][a-fA-F0-9])/pack("C", hex($1))/eg;
		$value =~ tr/+/ /;
		$value =~ s/%([a-fA-F0-9][a-fA-F0-9])/pack("C", hex($1))/eg;

		&jcode'convert(*name,'sjis');
		&jcode'convert(*value,'sjis');

		$value =~ s/</&lt;/g;
		$value =~ s/>/&gt;/g;
		$value =~ s/"/&quot;/g;
		$value =~ s/\r\n/<br>/g;
		$value =~ s/\r/<br>/g;
		$value =~ s/\n/<br>/g;

		$F{$name} = $value;
	}
	$ENV{'TZ'} = "JST-9";
}
