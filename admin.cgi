#!/usr/bin/perl
# ↑サーバに合わせて変更

# #############################################################
# ネット航海時代(admin.cgi)
# Copyright (C) 2002 コスミー, All rights reserved.
# #############################################################

# 以下設定
$adcgi = './admin.cgi';
$bdcol = "#000000";
$def_am = 1000;		# 管理用手紙の長さ(半角)

# 以下変更不要
%stay = ('1001' => 'エスタール星系', '1002' => 'シェスター星系' , '1003' => 'ピースフル星系' , '1004' => 'ラフレスタ星系' , '1005' => 'ミドリート星系' , '1006' => 'デュラーン星系' , '1007' => 'エイジア星系' , '1008' => 'アレシア星系' , '1009' => 'アリューシャ星系', '1010' => 'ジャグリ星系');

require 'jcode.pl';
require 'setting.cgi';
require 'sys.cgi';

# 設定ここまで

# ###################################################################
&error("ユーザーディレクトリ名を変更して下さい[setting.cgi]") if $usrdir eq 'userdir';
&decode;
if (!$F{'mode'})      { &top_view }
else                  { &{$F{'mode'}} }
exit;
# ##################################################################

# Sub Top View #
sub top_view {
	&header;
print <<TOP;
	<center><img src="$img/st2.gif" border=0>
	<form method=$method action=$adcgi>
	パスワード:<input type=password name=ps class=text size=$stx_wth>
	<input type=hidden name=mode value="admin">
	<input type=submit value="OK" class=button>
	</form></center>
TOP
	&footer;
}

# Sub Admin #
sub admin {
	&error("パスワード不正") if $F{'ps'} ne $adps;
	&header;
	$on_clickh = qq|onClick="return opWin('?mode=ahistory&ps=$F{'ps'}','win6')"|;
print <<ADM;
	<center><img src="$img/st2.gif" border=0>
	<form method=$method action=$adcgi><table><tr><td>
	<input type=radio name=mode value="del_view" checked>プレイヤーデータ<br>
	<input type=radio name=mode value="amail_form">メール<br>
	<a href="?mode=ahistory&ps=$F{'ps'}" $on_clickh target=_blank>受信BOX</a><br>
	<input type=hidden name=ps value="$F{'ps'}">
	<input type=submit value="OK">
	</td></tr></table></form></center>
ADM
	&footer;
}

# Sub Delete View #
sub del_view {
	&error("パスワード不正") if $F{'ps'} ne $adps;
	&get_all_users;
	@alllines = map  { $_->[0] }
			sort { $a->[1] cmp $b->[1] || $a->[2] cmp $b->[2] }
			map  { [$_,(split(/<>/))[30,31]] } @alllines if $F{'sort'};
	&header;
	@checked = (0,0);
	$checked[$F{'sort'}] = ' checked';
print <<DEL;
	<center><img src="$img/st2.gif" border=0>
	<table border=1 bordercolor=#ffffff bgcolor=#000000 cellspacing=0>
	<tr><td>チェックしたプレイヤーを削除できます。<br>
	<form method=$method action=$adcgi>
	<input type=radio name=sort value="0"$checked[0]>ID順 &nbsp;&nbsp;
	<input type=radio name=sort value="1"$checked[1]>IP順 &nbsp;&nbsp;
	<input type=hidden name=mode value="del_view">
	<input type=hidden name=ps value="$F{'ps'}">
	<input type=submit value="OK"></form></td></tr><tr><td>
	<form method=$method action=$adcgi><table>
	<tr><td>ID</td><td>名前</td><td>最終ログイン</td><td>メール</td>
	<td>サイト</td><td>IP</td><td>OS</td><td>ブラウザ</td></tr>
DEL
	foreach (@alllines) {
		($id,$name,$last,$mail,$url,$host,$os,$bz) = (split(/<>/))[0,1,24,28,29,30,31,33];
		&get_date("$last");		
		if ($mail) { $mail = "<a href=mailto:$mail>メール</a>" }
		if ($url) { $url = "<a href=$url target=_blank>サイト</a>" }
	        $on_click = qq|onClick="return opWin('$listcgi?mode=uprofile&uid=$id','win6')"|;
		print qq|<tr>\n<td nowrap><input type=checkbox name="$id" value="on">$id</td>\n|;
		print qq|<td nowrap><a href="$listcgi?mode=uprofile&uid=$id&return=1" $on_click target=_blank>$name</a></td><td nowrap>$date</td><td nowrap>$mail</td>|;
		print qq|<td nowrap>$url</td><td nowrap>$host</td><td nowrap>$os</td>|;
		print qq|<td nowrap>$bz</td>\n</tr>\n|;
	}
print <<DWN;
	<tr><td colspan=8>
	<input type=hidden name=mode value="delete">
	<input type=hidden name=ps value="$F{'ps'}">
	<input type=hidden name=sort value="$F{'sort'}">
	<div align=right><input type=submit value="OK" class=button></div>
	</td></tr></table></form></td></tr></table><br>
	<a href="$adcgi?mode=admin&ps=$F{'ps'}">トップ</a><br>
DWN
	&footer;
}

# Sub Delete #
sub delete {
	&error("パスワード不正") if $F{'ps'} ne $adps;
	&get_all_users;
	&lock;
	foreach (@alllines) {
		$id = (split(/<>/))[0];
		if ($F{"$id"}) { unlink("$usrdir\/$id\.dat") }
	}
	&unlock;
	$getallusersflag = 0;
	undef @alllines;
	&del_view;
}

# Sub Get Date #
sub get_date {
	($sec,$min,$hour,$day,$month,$year) = localtime($_[0]);
	$year += 1900;
	$month++;
	$date   = sprintf("%04d\/%02d\/%02d",$year,$month,$day);
}

# Sub Admin Mail Form #
sub amail_form {
	&error("パスワード不正") if $F{'ps'} ne $adps;
	&get_all_users;
	@alllines = map  { $_->[0] }
		    sort { $a->[1] cmp $b->[1] || $a->[2] cmp $b->[2] }
		    map  { [$_,(split(/<>/))[30,31]] } @alllines if $F{'sort'};
	&header;
print <<MAIL;
	<center><img src="$img/st2.gif" border=0>
	<table border=1 bordercolor=#000000 bgcolor=#000000 cellspacing=0>
	<tr><td>チェックしたプレイヤーに手紙を送れます。<br>
	一度に複数のプレイヤーに手紙を送れますが、<br>
	サーバ負荷の原因になりますので、大人数に送らないでください。<br><br>
MAIL
	if ($#sended >= 0) {
		foreach(@sended) {
			print qq|$_<br>\n|
		}
		print qq|以上のプレイヤーに手紙を送りました。|
	}
	@checked = (0,0);
	$checked[$F{'sort'}] = ' checked';
print <<MAILD;
	<form method=$method action=$adcgi>
	<input type=radio name=sort value="0"$checked[0]>ID順 &nbsp;&nbsp;
	<input type=radio name=sort value="1"$checked[1]>IP順 &nbsp;&nbsp;
	<input type=hidden name=mode value="amail_form">
	<input type=hidden name=ps value="$F{'ps'}">
	<input type=submit value="OK"></form></td></tr><tr><td>
	<form method=$method action=$adcgi><table>
	<tr><td>ID</td><td>名前</td><td>最終ログイン</td><td>メール</td>
	<td>サイト</td><td>IP</td><td>OS</td><td>ブラウザ</td></tr>
MAILD
	foreach (0 .. $#alllines) {
		($id,$name,$last,$mail,$url,$host,$os,$bz) = (split(/<>/,$alllines[$_]))[0,1,24,28,29,30,31,33];
		&get_date("$last");		
		if ($mail) { $mail = "<a href=mailto:$mail>メール</a>" }
		if ($url) { $url = "<a href=$url target=_blank>サイト</a>" }
	        $on_click = qq|onClick="return opWin('$listcgi?mode=uprofile&uid=$id','win6')"|;
		print qq|<tr>\n<td nowrap><input type=checkbox name="$_" value="$id">$id</td>\n|;
		print qq|<td nowrap><a href="$listcgi?mode=uprofile&uid=$id&return=1" $on_click target=_blank>$name</a></td><td nowrap>$date</td><td nowrap>$mail</td>|;
		print qq|<td nowrap>$url</td><td nowrap>$host</td><td nowrap>$os</td>|;
		print qq|<td nowrap>$bz</td>\n</tr>\n|;
	}
print <<MDWN;
	<tr><td colspan=8>
	<hr class=text>
	<textarea name=message cols=50 rows=10 class=text></textarea><br>
	<input type=hidden name=mode value="asend_mail">
	<input type=hidden name=anum value="$#alllines">
	<input type=hidden name=ps value="$F{'ps'}">
	<input type=hidden name=sort value="$F{'sort'}">
	<div align=right><input type=submit value="OK" class=button></div>
	</td></tr></table></form></td></tr></table><br>
	<a href="$adcgi?mode=admin&ps=$F{'ps'}">トップ</a><br>
MDWN
	&footer;
}

# Sub Admin Send Mail #
sub asend_mail {
	&error("パスワード不正") if $F{'ps'} ne $adps;
	&error("メールの長さは半角$def_am文字まで") if length $F{'message'} > $def_am;
	&error("メール内容が未入力です") if !$F{'message'};
	$F{'message'} =~ s/<br>//g;
	for (0 .. $F{'anum'}){
		if ($F{$_}) {
			if (@sended >= 100) {
				push(@sended ,"\<font color\=\'#FF0000\'\>一度に多く送りすぎです！上記以外は中止しました。\<\/font\>");
				last
			}
			&get_u($F{$_});
			if ($dead) { next }
			else {
				&add_record("管理者：「$F{'message'}」",1);
				$urecord  .= "管理者からの連絡があります<br>";
				&set_u
			}
			push(@sended ,$uname)
		}
	}
	&amail_form
}

# Sub Admin History #
sub ahistory {
	&error("パスワード不正") if $F{'ps'} ne $adps;
	@mailline = &open_dat("$datadir\/admin\.dat");
	&header;
	print qq|<table width="95%" border=1 bordercolor=#ffffff bgcolor=#000000 cellspacing=0><tr><td align=center>手紙</td></tr><tr><td>\n|;
	foreach (@mailline) { print "$_<br>\n" }
	print qq|</td></tr></table>\n</body>\n</html>\n|;
}

# Sub Add Record #
sub add_record {
	&get_date(time) if !$date;
	if ($_[1] && $_[0]) {
	    $words =  "[$date] $_[0]\n";
	    pop (@ulines) if @ulines >= $def_om;
	    unshift (@ulines,$words);
	}
	elsif ($_[0]) {
	    $words =  "[$date] $_[0]\n";
	    pop (@ilines) if @ilines >= $def_om;
	    unshift (@ilines,$words);
	}
}

# Sub Header #
sub header {
print <<HEAD;
Content-type: text/html

<html><head>
<meta http-equiv="Content-Type" content="text/html; charset=Shift_JIS">
<title>$title</title>
<SCRIPT LANGUAGE="JavaScript">
<!--
	var w = window;
	function opWin(url,wname){
	if ((w == window) || w.closed) {
		w = open(url,wname,"scrollbars=yes,resizable=yes,width=$smw_wth,height=$smw_hgt");
	} else {
		w.location.replace(url);
		w.focus();
	}
	return(false);
	}
//-->
</SCRIPT>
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
	print qq|<br><center>Star Traders2 GalaxyForce Ver.1.0 <br>\n|;
	print qq|<a href="http://webfactry.tripod.co.jp" target="_blank" title="WebFactry">Edit by:WebFactry</a><br>|;
	print qq|<br><center>ベーススクリプト by\n|;
	print qq|<br><center>ネット航海時代 Ver $ver<br>\n|;
	print qq|<a href="http://www.kosumi.vxx.jp/" target="_blank" title="ネット航海時代・配布元">Net Castle</a>|;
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
<B><font color=#FF0000>$_[0]</font></B>
<hr width=80%>
</center>
ERR
	&return_button if !$def_rb;
	&footer('no');
	exit;
}

# Sub Decode #
sub decode {
	if ($ENV{'REQUEST_METHOD'} eq "POST") {
		read(STDIN, $buffer, $ENV{'CONTENT_LENGTH'});
		@pairs = split(/&/, $buffer);
	} else { @pairs = split(/&/, $ENV{'QUERY_STRING'}); }

	foreach $pair (@pairs) {
		($name, $value) = split(/=/, $pair);
		$name =~ tr/+/ /;
		$name =~ s/%([a-fA-F0-9][a-fA-F0-9])/pack("C", hex($1))/eg;
		$value =~ tr/+/ /;
		$value =~ s/%([a-fA-F0-9][a-fA-F0-9])/pack("C", hex($1))/eg;

		&jcode'convert(*name,'sjis');
		&jcode'convert(*value,'sjis');

		$value =~ s/</&lt;/g;
		$value =~ s/>/&gt;/g;
		$value =~ s/\,/，/g;
		$value =~ s/\r\n/<br>/g;
		$value =~ s/\r/<br>/g;
		$value =~ s/\n/<br>/g;

		$F{$name} = $value;
	}
}
