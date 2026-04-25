#!/usr/bin/perl
# ↑サーバに合わせて変更

# #############################################################
# ネット航海時代(list.cgi)
# Copyright (C) 2002 コスミー, All rights reserved.
# #############################################################

# 以下設定

$def_ml		= 300;		# メールの長さ
$def_pj		= 50;		# 一ページに表示する数

# 以下変更不要
%stay = ('1001' => 'エスタール星系', '1002' => 'シェスター星系' , '1003' => 'ピースフル星系' , '1004' => 'ラフレスタ星系' , '1005' => 'ミドリート星系' , '1006' => 'デュラーン星系' , '1007' => 'エイジア星系' , '1008' => 'アレシア星系' , '1009' => 'アリューシャ星系', '1010' => 'ジャグリ星系');

require 'jcode.pl';
require 'setting.cgi';
require 'sys.cgi';
$mel_img = qq|<img src="$img/mail.gif" border=0>|;
$url_img = qq|<img src="$img/url.gif" border=0>|;
# 設定ここまで

# ###################################################################
&error("ユーザーディレクトリ名を変更して下さい[setting.cgi]") if $usrdir eq 'userdir';
&decode;
if ($F{'id'} =~ /\W/) { &error('不正な入力です'); }
if (!$F{'mode'})      { &error('不正な呼び出しです');     }
else                  { require "$mailcgi" if $F{'mode'} =~ /mail/;
			require 'intro.cgi' if ($F{'mode'} eq 'introduce') || ($F{'mode'} eq 'set_introduce');
			&{$F{'mode'}}   }
exit;
# ##################################################################

# Sub History #
sub history {
	&header;
	&get_me($F{'id'});
	&title;
	&table('up','95%','1');
	&label('履歴');
	foreach (@ilines) { print "$_<br>\n" }
	&table('down');
	print qq|<br>\n</body>\n</html>\n|;
}

# Sub Event Look #
sub event_look {
	my @eventline = &open_dat($eventdat);
	&header;
	&title;
	&table('up','95%','1');
	&label('事件');
	foreach (@eventline) { print "$_<br>\n" }
	&table('down');
	print qq|<br>\n</body>\n</html>\n|;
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

# Sub Label #
sub label {
	print qq|<div align=center>\n|;
	print qq|$_[0]\n|;
	print qq|</div>\n|;
	print qq|<br>\n|;
}


# Sub Player List #
sub player_list {
	&header;
	&title;
	&table('up','95%',1);

	print qq|<a href=$listcgi?mode=player_list&sort=0>[ID]</a>\n|;
	print qq|<a href=$listcgi?mode=player_list&sort=1>[名前]</a>\n|;
	print qq|<a href=$listcgi?mode=player_list&sort=4>[資金]</a>\n|;
	print qq|<a href=$listcgi?mode=player_list&sort=8>[諜報]</a>\n|;
	print qq|<a href=$listcgi?mode=player_list&sort=9>[戦士]</a>\n|;
	print qq|<a href=$listcgi?mode=player_list&sort=10>[運搬]</a>\n|;
	print qq|<a href=$listcgi?mode=player_list&sort=14>[所持艦数]</a><br>\n|;
	&get_all_users;
	$st = $F{'sort'};
	$lbl = $st ==  8 ? '諜報名声' :
		 $st ==  9 ? '戦士名声' :
		 $st == 10 ? '運搬名声' :
		 $st == 14 ? '所持艦数' :
				 '艦隊一覧';

	if	($st == 0) {
		@alllines = map  { $_->[0] }
				sort { $a->[1] <=> $b->[1] }
				map  { [$_,(split(/<>/))[$st]] } @alllines;
	}
	elsif ($st == 1) {
		@alllines = map  { $_->[0] }
				sort { $a->[1] cmp $b->[1] }
				map  { [$_,(split(/<>/))[$st]] } @alllines;
	}
	elsif ($st == 14) {
		@alllines = map  { $_->[0] }
				sort { $b->[1] <=> $a->[1] }
				map  { $ships = (split(/<>/))[$st]; [$_,$num = split(/△/,$ships)] } @alllines;
	}
	else {
		@alllines = map  { $_->[0] }
				sort { $b->[1] <=> $a->[1] }
				map  { [$_,(split(/<>/))[$st]] } @alllines;
	}

	&page($F{'pg'},$#alllines,$def_pj);
	print qq|<b><a href=$listcgi?mode=player_list&pg=$back&sort=$st>[前]</a></b>| if $back >= 0;
	print qq|<b><a href=$listcgi?mode=player_list&pg=$next&sort=$st>[次]</a></b>| if $end != $total;

	for ($i=0; $i <= $#alllines; $i += $def_pj) {
		$pge_nm = $i / $def_pj + 1;
		$tag = $i == $F{'pg'} ? "[$pge_nm]" : "<a href=$listcgi?mode=player_list&pg=$i&sort=$st>[$pge_nm]</a>";
		print qq|<b>$tag</b>|;
	}

	print qq|<br><br>\n|;
	&label($lbl);

	print qq|<table align=center width=100%>\n|;
	foreach ($start .. $end) {
		($uid,$uname,$usex,$umoney,$uarea,$xx) = 
		(split(/<>/,$alllines[$_]))[0,1,3,4,15,$st];
		$sex_img = $usex ? 'jag.gif' : 'ren.gif';
		print qq|<tr>\n|;
		print qq|<td><a href=$listcgi?mode=uprofile&uid=$uid&return=1>$uname</a></td>\n|;
		print qq|<td><img src="$img/$sex_img"></td>\n|;
		print qq|<td>$stay{"$uarea"}</td>\n|;
		if ($st == 8 || $st == 9 || $st == 10) { $lbl = "$xx pt" }
		elsif ($st == 10)	{ $lbl = "$xx G"  }
		elsif ($st == 14) { $xx = split(/△/,$xx); $lbl = "$xx 艦隊" }
		else	{ $lbl = "$umoney G"  }
		print qq|<td align=right nowrap>$lbl</td>\n|;
		print qq|</tr>\n|;
	}
	print qq|</table>\n|;
	&table('down');
	print qq|<br>\n</body>\n</html>\n|;
}

# Sub U Profile #
sub uprofile {
	&get_u($F{'uid'});
	if ($umail) { $umail = "<a href=mailto:$umail>$mel_img</a>" }
	if ($uurl) { $uurl = "<a href=$uurl target=_blank>$url_img</a>" }
	$ship_total = @uship_ind;
	my($i) = 0;
	foreach (@uship_ind) {
		@{$uship[$i]} = split(/,/,$_);
		$i++;
	}
	&header;
	&title;
	&table('up','90%',1);
	($item_detail = $uitem_line) =~ s/,/　/g;
print <<PROF;
<table border=0 cellspacing=0 cellpadding=1 width=100%>
<tr><td>名前：$uname $umail $uurl</td></tr>
<tr><td>艦隊数：$ship_total</td><td>資金：$umoney G</td></tr>
<tr><td colspan=2>所属：$uip</td></tr>
</table><table border=0 cellspacing=0 cellpadding=1 width=100%>
<tr><td>
<br>
諜報名声：$uadven<br>
戦士名声：$upiracy<br>
運搬名声：$utrade<br><br>
財宝・情報：<br>$item_detail<br><br>
現在エリア：$stay{"$uarea"}</td><td align=right>
PROF
	&uships;
	print qq|</td></tr></table><br>\n|;
	print qq|<hr class=text>\n| if $uintro;
	print qq|<b>$uintro</b>\n| if $uintro;
	print qq|<br><br>\n|;
	&return_button("player_list",'','button') if $F{'return'};
	&table('down');
	print qq|<br>\n</body>\n</html>\n|;
}

# Sub U Ships #
sub uships {
	for ($i=0; $i <= 16; $i++){
		if(!$uship[$i][0]){ $uship[$i][0] = $damgif; }
	}
print <<SHIP_TABLE;
<table border=0 cellspacing=0 cellpadding=0 background="$img/$seaimg">
<tr>
<td height=20 width=20 align=center valign=center><br></td>
<td height=20 width=20 align=center valign=center><br></td>
<td height=20 width=20 align=center valign=center><img src="$img/$uship[11][0]" alt="$uship[11][6]" width=20></td>
<td height=20 width=20 align=center valign=center><img src="$img/$uship[15][0]" alt="$uship[15][6]" width=20></td>
<td height=20 width=20 align=center valign=center><br></td>
</tr>
<tr>
<td height=20 width=20 align=center valign=center><br></td>
<td height=20 width=20 align=center valign=center><img src="$img/$uship[9][0]" alt="$uship[9][6]" width=20></td>
<td height=20 width=20 align=center valign=center><img src="$img/$uship[3][0]" alt="$uship[3][6]" width=20></td>
<td height=20 width=20 align=center valign=center><img src="$img/$uship[7][0]" alt="$uship[7][6]" width=20></td>
<td height=20 width=20 align=center valign=center><img src="$img/$uship[13][0]" alt="$uship[13][6]" width=20></td>
</tr>
<tr>
<td height=20 width=20 align=center valign=center><img src="$img/$uship[6][0]" alt="$uship[6][6]" width=20></td>
<td height=20 width=20 align=center valign=center><img src="$img/$uship[2][0]" alt="$uship[2][6]" width=20></td>
<td height=20 width=20 align=center valign=center><img src="$img/$uship[0][0]" alt="$uship[0][6]" width=20></td>
<td height=20 width=20 align=center valign=center><img src="$img/$uship[1][0]" alt="$uship[1][6]" width=20></td>
<td height=20 width=20 align=center valign=center><img src="$img/$uship[5][0]" alt="$uship[5][6]" width=20></td>
</tr>
<tr>
<td height=20 width=20 align=center valign=center><br></td>
<td height=20 width=20 align=center valign=center><img src="$img/$uship[10][0]" alt="$uship[10][6]" width=20></td>
<td height=20 width=20 align=center valign=center><img src="$img/$uship[4][0]" alt="$uship[4][6]" width=20></td>
<td height=20 width=20 align=center valign=center><img src="$img/$uship[8][0]" alt="$uship[8][6]" width=20></td>
<td height=20 width=20 align=center valign=center><img src="$img/$uship[14][0]" alt="$uship[14][6]" width=20></td>
</tr>
<tr>
<td height=20 width=20 align=center valign=center><br></td>
<td height=20 width=20 align=center valign=center><br></td>
<td height=20 width=20 align=center valign=center><img src="$img/$uship[12][0]" alt="$uship[12][6]" width=20></td>
<td height=20 width=20 align=center valign=center><img src="$img/$uship[16][0]" alt="$uship[16][6]" width=20></td>
<td height=20 width=20 align=center valign=center><br></td>
</tr>
</table>
SHIP_TABLE
}


# Sub ID List #
sub id_list {
	&header;
	&title;
	&get_all_users;
	print qq|<table border=1 width="100%" bgcolor=$t_bgcol bordercolor=$bdcol cellspacing=0>\n|;
	foreach (@alllines) {
		($id,$name,$sex) = (split(/<>/))[0,1,3];
		$sex_img = $sex ? 'jag.gif' : 'ren.gif';
		print qq|<tr><td>$id</td><td><img src="$img/$sex_img"></td><td>$name</td></tr>\n|;
	}
	print qq|</table>|;
	print qq|<br>\n</body>\n</html>\n|;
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

# Sub Return Button #
sub return_button {
	$type = $_[2];
	$type = 'link' if $def_rb;
	print qq|<a href=$listcgi?mode=$_[0]>$bak_lbl</a><br>\n| if $type eq 'link';
	print qq|<div align=center><input type=button value="$bak_lbl" onClick="history.back()" class=button></div>| if $type eq 'button';
	print qq|<br>\n| if $_[1] eq 'br';
}

# Sub Page #
sub page {
	($first,$total,$eachpage) = @_;
	$start = $first eq '' ? 0 : $first;
	$end   = $start + ($eachpage - 1);
	$end   = $total if $end >= $total;
	$next  = $end + 1;
	$back  = $start - $eachpage;
}

# Sub Error #
sub error {
	$_[1] || &unlock;
	if (!$headflag) { &header }
print <<ERR;
<center>
<hr width=80%>
<B><font color=#FF0000>$_[0]</font></B>
<hr width=80%>
</center>
ERR
	&return_button('','','button') if !$def_rb;
	print qq|<br>\n</body></html>|;
	exit;
}

# Sub Title #
sub title {
	print qq|<center><img src="$img/st2.gif" border=0>\n|;
}

# Sub Table #
sub table {
if($_[0] eq 'up') {
print <<TAB;
	<center>
	<table border=$_[2] width="$_[1]" bgcolor=$t_bgcol bordercolor=$bdcol cellspacing=0>
	<tr><td>
TAB
}
if($_[0] eq 'down') {
print <<TAB;
	</td></tr>
	</table>
	</center>
TAB
}
}