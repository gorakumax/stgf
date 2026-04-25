#!/usr/bin/perl
# ↑サーバに合わせて変更

# #############################################################
# ネット航海時代(new.cgi)
# Copyright (C) 2002 コスミー, All rights reserved.
# #############################################################

# 以下設定

$def_mp		= 250;		# 人数制限(200以下推奨)
$def_fm		= 20000;	# 開始所持金
$capacity	= 120;		# 登録時の船長パラメータの合計

require 'jcode.pl';
require 'setting.cgi';
require 'sys.cgi';
# 設定ここまで

#########################################################
&decode;
if (!$F{'mode'})                { &new_regist     }
else                            { &{$F{'mode'}}   }
exit;
#########################################################

# Sub New Regist #
sub new_regist {
	&dead_check;
	&restrict;
	&header;
	&title;
	&table('up',300);
	&label('新規登録');
	&return_button('','br','link');

print <<NEW;
<P align="center">名前<br>
<input type=text name=nm class=text size=$stx_wth><br>
パスワード<br>
<input type=password name=ps class=text size=$stx_wth><br>
メール（任意）<br>
<input type=text name=ml class=text size=$ltx_wth><br>
サイトアドレス（任意）<br>
<input type=text name=ul class=text size=$ltx_wth><br>
<br>所属軍<br>
<input type=radio name=sx value="0" checked> <img src="$img/$ren_img"> 銀河連邦軍
<br><input type=radio name=sx value="1"> <img src="$img/$jag_img"> 解放戦線軍
<br><br>スタート地点<br>
<select name="port">
<option value="1001△101">惑星リスター
<option value="1004△401">惑星アーレス
<option value="1003△301">惑星マルリータ（非戦闘惑星）
</select><br>
<br>艦隊パラメータ（合計で$capacity）：<br>
戦闘力<input type=text name=atk class=text size=5><br>
指揮力<input type=text name=cmd class=text size=5><br>
航海力<input type=text name=nav class=text size=5><br>
<input type=hidden name=mode value="set_regist">
NEW
	&submit_button;
	&table('down');
	&home_button;
	&footer;
}

# Sub Return Button #
sub return_button {
    $type = $_[2];
    $type = 'link' if $def_rb;
    print qq|<P align="center"><a href="$seacgi">$bak_lbl</a><br>\n| if $type eq 'link';
    print qq|<div align=center><input type=button value="$bak_lbl" onClick="history.back()" class=button></div>| if $type eq 'button';
    print qq|<br>\n| if $_[1] eq 'br';
}

# Sub Dead Check #
sub dead_check {
	&get_all_users;
	$now = time;
	foreach (@alllines) {
		($aid,$alast)  = (split(/<>/))[0,24];
		$passed = int(($now - $alast) / (1 * 60 * 60 * 24));
		if ($passed > $def_dead) { unlink("$usrdir/$aid\.dat") }
	}
}

# Sub Restriction #
sub restrict {
	opendir (DIR, "$usrdir") || die "ユーザディレクトリをオープンできませんでした\n";
	@usrfiles = readdir (DIR);
	closedir (DIR);
	&get_cookie;
	if( ($def_mp && (@usrfiles - 2) >= $def_mp) || ($def_ip && $c_id)) { &error("現在、制限により登録できません") }
}

# Sub Submit Button #
sub submit_button {
	print qq|<input type=submit value="OK" class=button>\n|;
}

# Sub Table #
sub table {
if($_[0] eq 'up') {
print <<TAB;
	<center><form method=$method action=$newcgi>
	<table width="$_[1]">
	<tr><td>
TAB
}
if($_[0] eq 'down') {
print <<TAB;
	</td></tr>
	</table></form>
	</center>
TAB
}
}

# Sub Label #
sub label {
	print qq|<div align=center>\n|;
	print qq|$_[0]\n|;
	print qq|</div>\n|;
	print qq|<br>\n|;
}

# Sub Set Regist #
sub set_regist {
	&error("名前を登録してください")	      if !$F{'nm'};
	&error("名前は半角$def_nb文字まで")	   if length $F{'nm'} > $def_nb;
	&error("名前にスペースは入れないでください") if $F{'nm'} =~ / / || $F{'nm'} =~ /　/;
	&error("半角コロン「:」は使用できません") if  $F{'nm'} =~ /:/;
	&error("三角「△」は使用できません")	  if  $F{'nm'} =~ /△/;
	&error("パスワードを登録してください")	if !$F{'ps'};
	&error("メールの入力が不正です")	      if  $F{'ml'} && $F{'ml'} !~ /(.*)\@(.*)\.(.*)/;
	&error("船長パラメータの合計は$capacityになるようにしてください")  if ($F{'atk'} + $F{'cmd'} + $F{'nav'}) != $capacity;
	&error("船長パラメータに負の値は設定できません") if ( ($F{'atk'} < 0) || ($F{'cmd'} < 0) || ($F{'nav'} < 0) );

	&get_all_users;
	$def_mp && @alllines >= $def_mp && &error("現在、プレイヤー数が$def_mp人に達した為、新規登録停止中です。");
	&get_host;
	&get_agent;

	($namecheck) = grep { $_->[0] eq $F{'nm'} }
	   	   	 map  { [(split(/<>/))[1]] } @alllines;
	($mailcheck) = grep { $_->[0] && $_->[0] eq $F{'ml'} }
	   	   	 map  { [(split(/<>/))[28]] } @alllines if $F{'ml'};
	($urlcheck)  = grep { $_->[0] && $_->[0] eq $F{'ul'} }
	   	   	 map  { [(split(/<>/))[29]] } @alllines if $F{'ul'};
	($ipcheck)   = grep { &ip_check($host,$_->[0]) && ($os eq $_->[1]) && ($bz eq $_->[2]) }
	   	   	   map  { [(split(/<>/))[30,31,33]] } @alllines if $def_ip;
	($idcheck)   = map  { $_->[0] }
	   	   	 sort { $b->[0] <=> $a->[0] }
	   	   	 map  { [(split(/<>/))[0]] } @alllines;

	if ($F{'ps'} =~ s/^$def_ei//) { undef $ipcheck }
	if ($namecheck) { &error("その名前は既に使用されています") }
	if ($mailcheck) { &error("そのメールは既に使用されています") }
	if ($urlcheck)  { &error("そのサイトアドレスは既に使用されています") }
	if ($ipcheck)   { &error("同じホストIPを持つプレイヤーが既にいる為新規登録できません") }

	$id   = sprintf("%05d",$idcheck + 1);
	$name = $F{'nm'};
	$pass = &set_crypt($F{'ps'});
	$sex  = $F{'sx'};
	$mail = $F{'ml'};
	$url  = $F{'ul'};
	$atk  = $F{'atk'} ? $F{'atk'} : 0;
	$cmd  = $F{'cmd'} ? $F{'cmd'} : 0;
	$nav  = $F{'nav'} ? $F{'nav'} : 0;
	($area,$port) = split(/△/,$F{'port'});

	$money = $def_fm;
	$food = 0;
	$sailor = 0;
	$piracy = $trade = $adven = 0;
	$point = 1;
	$last = time - 86400;

	&set_me;
	chmod(0666,"$usrdir\/$id\.dat");

	$F{'id'} = $id;

	&set_cookie;
	&header;
	&table('up',300);
	&title;
	&label('登録完了');

	print qq|登録が完了しました<br>\n|;
	print qq|IDは$idです。<br>\n|;
	print qq|パスワードは$F{'ps'}です。<br><br>\n|;
	print qq|IDとパスワードはメモしておいてください。<br>\n|;

	print qq|<P align="center"><a href="$seacgi">戻る</a>\n|;
	&table('down');
	&home_button;
	&footer;
}

# Sub IP Check #
sub ip_check {
    $X = $_[0]; $Y = $_[1];
    $X =~ s/(\d+)\.(\d+)\.(\d+)\.(\d+)/$1\.$2\.$3\./;
    $Y =~ s/(\d+)\.(\d+)\.(\d+)\.(\d+)/$1\.$2\.$3\./;
    if ($X eq $Y) { return 1 } else { return 0 }
}

# Sub Title #
sub title {
	print qq|<center><img src="$img/st2.gif" border=0><br></center>\n|;
}

# Sub Home Button #
sub home_button {
    if (!$def_ho) { return }
    print qq|<br><center>|;
    print qq|<a href=$hom_url target=$hom_tgt>$hom_lbl</a><br>\n|;
    print qq|</center>\n|;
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
	print qq|<br><center>ネット航海時代 Ver $ver<br>\n|;
	print qq|<a href="http://www.kosumi.vxx.jp/" target="_blank" title="ネット航海時代・配布元">Net Castle</a>|;
	print qq|</font></center>\n</body>\n</html>\n|;
	}
}

# Sub Set Cryptogram #
sub set_crypt {
	return $_[0] if !$def_cp;
	srand($$ | time);
	$xx = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
		. "abcdefghijklmnopqrstuvwxyz"
		. "0123456789./";
	$salt  = substr($xx,int(rand(64)),1);
	$salt .= substr($xx,int(rand(64)),1);
	return $crypt = crypt($_[0],$salt);
}

# Sub Error #
sub error {
	$_[1] || &unlock;
	if (!$headflag) { &header }
	print qq|<center>\n|;
	print qq|<hr width=80%>\n|;
	print qq|<B><font color=#FF0000>$_[0]</font></B>\n|;
	print qq|<hr width=80%>\n|;
	print qq|</center>\n|;
	&return_button('','','button') if !$def_rb;
	&footer;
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

# Sub Get Cookie #
sub get_cookie { 
	@pairs = split(/\;/,$ENV{'HTTP_COOKIE'});
	foreach $pair (@pairs) {
		my($name, $value) = split(/\=/, $pair);
		$name =~ s/ //g;
		$DUMMY{$name} = $value;
	}
	@pairs = split(/\,/,$DUMMY{$cookname});
	foreach $pair (@pairs) {
		my($name, $value) = split(/\:/, $pair);
		$COOKIE{$name} = $value;
	}
	$c_id = $COOKIE{'id'};
	$c_ps = $COOKIE{'ps'}
}

# Sub Set Cookie #
sub set_cookie {
	# クッキーは未更新削除期間有効
	($secg,$ming,$hourg,$mdayg,$mong,$yearg,$wdayg,$ydayg,$isdstg) = gmtime(time + $def_dead*24*60*60);
	($secg,$ming,$hourg,$mdayg,$mong,$yearg,$wdayg,$ydayg,$isdstg) = gmtime(time - 1) if $_[0] eq 'del';
	$yearg += 1900;
	if ($secg  < 10) { $secg  = "0$secg";  }
	if ($ming  < 10) { $ming  = "0$ming";  }
	if ($hourg < 10) { $hourg = "0$hourg"; }
	if ($mdayg < 10) { $mdayg = "0$mdayg"; }
	$month = ('Jan','Feb','Mar','Apr','May','Jun','Jul','Aug','Sep','Oct','Nov','Dec')[$mong];
	$youbi = ('Sunday','Monday','Tuesday','Wednesday','Thursday','Friday','Saturday')[$wdayg];
	$date_gmt = "$youbi, $mdayg\-$month\-$yearg $hourg:$ming:$secg GMT";
	$cook = "id\:$F{'id'}\,ps\:$F{'ps'}";
	print "Set-Cookie: $cookname=$cook; expires=$date_gmt\n";
}

# Sub Get Host #
sub get_host {
	$host = $ENV{'REMOTE_HOST'};
	$ad = $ENV{'REMOTE_ADDR'};
	if ($get_remotehost) {
		if ($host eq "" || $host eq "$ad") {
			$host = gethostbyaddr(pack("C4",split(/\./,$ad)),2);
		}
	}
	if ($host eq "") { $host = $ad }
}

# Sub Get Agent #
sub get_agent {
	$bz = $os = $ENV{'HTTP_USER_AGENT'};

	$_ = $bz;
	$bz = /MSIE 3/i		 ? 'MSIE 3':
		  /MSIE 4/i		 ? 'MSIE 4':
		  /MSIE 5/i		 ? 'MSIE 5':
		  /MSIE 6/i		 ? 'MSIE 6':
		  /MSIE 7/i		 ? 'MSIE 7':
		  /MSIE 8/i		 ? 'MSIE 8':
		  /Mozilla\/2/i	 ? 'Netscape 2':
		  /Mozilla\/3/i	 ? 'Netscape 3':
		  /Mozilla\/4/i	 ? 'Netscape 4':
		  /Mozilla\/5/i	 ? 'Netscape 5':
		  /Netscape ?6/i	? 'Netscape 6':
		  /Netscape ?7/i	? 'Netscape 7':
		  /Netscape ?8/i	? 'Netscape 8':
		  /AOL/			 ? 'AOL':
		  /Opera/i		  ? 'Opera':
		  /Lynx/i		   ? 'Lynx':
		  /Cuam/i		   ? 'Cuam':
		  /DoCoMo/i		 ? 'i-mode':
		  /J-PHONE/i		? 'J-Skyweb':
		  /Internet Ninja/i ? 'Internet Ninja':
							  'Unknown Browser';
	$_ = $os;
	$os = /Windows 95/i	   || /Win95/i	  ? 'Win95':
		  /Windows 9x/i	   || /Win 9x/i	  ? 'WinMe':
		  /Windows 98/i	   || /Win98/i	  ? 'Win98':
		  /Windows XP/i	   || /WinXP/i	  ? 'WinXP':
		  /Windows NT 5\.1/i || /WinNT 5\.1/i ? 'WinXP':
		  /Windows NT 5/i	   || /WinNT 5/i	  ? 'Win2000':
		  /Windows 2000/i	   || /Win2000/i	  ? 'Win2000':
		  /Windows NT/i	   || /WinNT/i	  ? 'WinNT':
		  /Windows CE/i	   || /WinCE/i	  ? 'WinCE':
		  /Mac/i					  ? 'Mac':
		  /sharp pda browser/i			  ? 'ZAURUS':
		  /X/			   ||
		  /Sun/i		   ||
		  /Linux/i		   ||
		  /HP-UX/i		   ||
		  /OSF1/i		   ||
		  /IRIX/i		   ||
		  /BSD/i					  ? 'UNIX':
								    'Unknown Os';
}