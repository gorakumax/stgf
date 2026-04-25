#!/usr/bin/perl
# ↑サーバに合わせて変更

# #############################################################
# ネット航海時代
# Copyright (C) 2002 コスミー, All rights reserved.
# E-Mail : impulse@kun.ne.jp
# Web : http://www.kosumi.vxx.jp/
# 本スクリプトはフリーウェアです。
# 利用する方は次のURL:http://www.kosumi.vxx.jp/rules.htm
# に記載された利用規定に同意したものと見なします。
# 著作権はコスミーが保有しますが、
# 本スクリプトの一部においてMissing Link様の保有する「PeoPle」より
# 引用させていただいております。
# 引用部分についての著作権等はMissing LinkのSho様に帰属いたしますので、
# 詳しくはReadMeをご覧下さい。(Missing Link:http://www.area-s.com/)
# 本スクリプトを利用した事によるいかなる損害も作者(コスミー)は一切の責任を負いません。
# 質問等はサポート掲示板へ(http://www.kosumi.vxx.jp/support.htm)
# #############################################################

# 以下設定

$g_basedat	= 'base.dat';	# 交易品基本価格
$yarddat	= 'item.dat';	# 船価格および販売港
$adfiles	= 'a_list.dat';	# 冒険情報リスト

$trade_lower	= 0.7;		# 物価の下限(0.5以上)
$trade_upper	= 1.3;		# 物価の上限(1.5以下)
$flac       	= 0.00000002;	# 1Gに対する変動量
$sell_rate  	= 0.6;		# 売却時の値段(買値×)
$cf		= 213;		# 交易品のランダム変動係数(適当な整数,0なら変動しない)
$cycle		= 2;		# ランダム変動の周期(日)
$pay		= 200;		# 水夫一人当たりの雇用料
$f_price	= 10;		# 食料１当たりの価格
$time_scale	= 250;		# 移動時間200～500推奨
$waste		= 0.002;	# 水夫一人が一秒に消費する食料
$cont		= 5;		# 連続戦闘制限（分）
$same		= 0.1;		# 同一相手制限（日）
$stop		= 3;		# 係留時間（時）
$robmoney	= 10;		# 戦闘で奪われる資金の率((%)
$atk_limit	= 400;		# 戦闘力限界
$cmd_limit	= 150;		# 指揮力限界
$nav_limit	= 200;		# 航海力限界
$newcity	= 100000;	# 町の新設に必要な額
$poten		= 30000;	# 町の初期HP
$r_fee		= 50;		# 町の修理費用(HP1当たり)
$atkfee		= 200000;	# 町への工作必要額
$cityatked 	= 1000;		# 工作時のダメージ
$citypwr	= 400;		# 町の基本攻撃力
$cl_limit	= 15;		# 町の搬入可能数(交易品)
$cs_limit	= 20;		# 町の搬入可能数(船)
$rookie		= 30;		# ルーキー数
$retry		= -1;		# 再登録制限(時)(マイナスなら制限なし)

$x_rev	= 85;			# 地図の(0,0)の値（ピクセル）
$y_rev	= 73;
$map_x	= 0.556;		# x方向の１°当たりのピクセル数、(地図の幅)/360
$map_y	= 0.733;		# (地図の縦)/180
$map_height = 132;		# 地図の縦
$map_width = 200;		# 地図の幅
$move_ship = "move.gif";	# 移動用船画像
$move_width = 400;		# 移動距離（ピクセル）

# ↓各ポイントでのメッセージ('宇宙空間','スペースポート','スペースドック','トレードマーケット','ベース','パブ','アタック')
@ms = ( '' , '「宇宙海賊には気を付けろよ」' , '「資金がたまれば買い換えだな」' , '「トレードの基本は安く買って高く売ることだ」' , '「安ければ買いだな」' , '「酒場は港のオアシスさ！」' , 'Good luck !');

require 'jcode.pl';
require 'setting.cgi';		# セッティングファイル
require 'sys.cgi';

# 設定ここまで

# ###################################################################
&error("ユーザーディレクトリ名を変更して下さい[setting.cgi]") if $usrdir eq 'userdir';
&decode;
if ($F{'id'} =~ /\W/) { &error('不正な入力です') }
if (!$F{'mode'})      { require 'rank.cgi'; &start_view }
else                  {
				if	(($F{'mode'} eq 'trade_sell') || ($F{'mode'} eq 'trade_buy')) { require 'trade.cgi' }
				elsif ($F{'mode'} eq 'move') { require 'move.cgi' }
				elsif (($F{'mode'} eq 'bar_trade') || ($F{'mode'} eq 'adven')) { require 'bar.cgi' }
				elsif (($F{'mode'} eq 'rep_ship') || ($F{'mode'} eq 'buy_ship') || ($F{'mode'} eq 'sell_ship')) { require 'yard.cgi' }	
				elsif ($F{'mode'} eq 'battle') { require 'battle.cgi' }
				elsif ($F{'mode'} =~ /city/) { require 'city.cgi' }
				elsif ($F{'mode'} =~ /ctrade/) { require 'ctrade.cgi' }
				elsif ($F{'mode'} =~ /cadmin/) { require 'cadmin.cgi' }
				elsif ($F{'mode'} eq 'cbattle_atk')	{ require 'cbattle.cgi' }
				&{$F{'mode'}}   }
exit;
# ###################################################################

# Sub Ships #
sub ships {
	if ( $#ship_ind < 0 && $money < 2000 ) {
		print qq|<form method=$method action=$seacgi>船を失い、<br>資金も底をつきました。<br>一から出直しますか？<br>\n|;
		print qq|<input type=hidden name=mode value="restart">\n|;
		&id_ps;
		&submit_button;
		print qq|</form>\n|;
		return
	}
	for ($i=0; $i <= 16; $i++){
		if(!$ship[$i][0]){ $ship[$i][0] = $damgif; }
	}
print <<SHIP_TABLE;
<table border=0 cellspacing=0 cellpadding=0 background="$img/$seaimg" cols=5>
<tr>
<td height=40 width=40 align=center valign=center><br></td>
<td height=40 width=40 align=center valign=center><br></td>
<td height=40 width=40 align=center valign=center><img src="$img/$ship[11][0]" alt="$ship[11][6](HP$ship[11][4])"></td>
<td height=40 width=40 align=center valign=center><img src="$img/$ship[15][0]" alt="$ship[15][6](HP$ship[15][4])"></td>
<td height=40 width=40 align=center valign=center><br></td>
</tr>
<tr>
<td height=40 width=40 align=center valign=center><br></td>
<td height=40 width=40 align=center valign=center><img src="$img/$ship[9][0]" alt="$ship[9][6](HP$ship[9][4])"></td>
<td height=40 width=40 align=center valign=center><img src="$img/$ship[3][0]" alt="$ship[3][6](HP$ship[3][4])"></td>
<td height=40 width=40 align=center valign=center><img src="$img/$ship[7][0]" alt="$ship[7][6](HP$ship[7][4])"></td>
<td height=40 width=40 align=center valign=center><img src="$img/$ship[13][0]" alt="$ship[13][6](HP$ship[13][4])"></td>
</tr>
<tr>
<td height=40 width=40 align=center valign=center><img src="$img/$ship[6][0]" alt="$ship[6][6](HP$ship[6][4])"></td>
<td height=40 width=40 align=center valign=center><img src="$img/$ship[2][0]" alt="$ship[2][6](HP$ship[2][4])"></td>
<td height=40 width=40 align=center valign=center><img src="$img/$ship[0][0]" alt="$ship[0][6](HP$ship[0][4])"></td>
<td height=40 width=40 align=center valign=center><img src="$img/$ship[1][0]" alt="$ship[1][6](HP$ship[1][4])"></td>
<td height=40 width=40 align=center valign=center><img src="$img/$ship[5][0]" alt="$ship[5][6](HP$ship[5][4])"></td>
</tr>
<tr>
<td height=40 width=40 align=center valign=center><br></td>
<td height=40 width=40 align=center valign=center><img src="$img/$ship[10][0]" alt="$ship[10][6](HP$ship[10][4])"></td>
<td height=40 width=40 align=center valign=center><img src="$img/$ship[4][0]" alt="$ship[4][6](HP$ship[4][4])"></td>
<td height=40 width=40 align=center valign=center><img src="$img/$ship[8][0]" alt="$ship[8][6](HP$ship[8][4])"></td>
<td height=40 width=40 align=center valign=center><img src="$img/$ship[14][0]" alt="$ship[14][6](HP$ship[14][4])"></td>
</tr>
<tr>
<td height=40 width=40 align=center valign=center><br></td>
<td height=40 width=40 align=center valign=center><br></td>
<td height=40 width=40 align=center valign=center><img src="$img/$ship[12][0]" alt="$ship[12][6](HP$ship[12][4])"></td>
<td height=40 width=40 align=center valign=center><img src="$img/$ship[16][0]" alt="$ship[16][6](HP$ship[16][4])"></td>
<td height=40 width=40 align=center valign=center><br></td>
</tr>
</table>
SHIP_TABLE
}

# Sub Status #
sub status {
	&fleet;
	&load_data;
	$rest = $total - $total_load - $food - $sailor;
	($load_detail =$load) =~ s/△/　/g;
	($item_detail =$item_line) =~ s/,/　/g;
	#アイテム攻撃力
	$lvl = int(5.9 * log($aexp + 4792) - 50);
	@item_ind = split(/,/,$item_line);
	$itm = int(@item_ind * ($lvl /2));
	$load_detail .= '<br>';
	$item_detail .= '<br>';
	my $now_price = sprintf "%3.2f" , $p_price*100;
	my $avoid = int($cmd/ 3);
	$message .= $record;
	$record = '';
	$message = '<br>' if !$message;
	my $alv = &level($aexp);
	my $plv = &level($pexp);
	my $tlv = &level($texp);
	$on_clickf = qq|onClick="return opWin('$listcgi?mode=player_list','win6')"|;
	$on_clickh = qq|onClick="return opWin('$listcgi?mode=history&id=$id&ps=$F{'ps'}','win6')"|;
	$on_clicke = qq|onClick="return opWin('$listcgi?mode=event_look','win6')"|;
	$on_clickm = qq|onClick="return opWin('$listcgi?mode=mail_form&id=$id&ps=$F{'ps'}','win6')"|;
	$on_clicki = qq|onClick="return opWin('$listcgi?mode=introduce&id=$id&ps=$F{'ps'}','win6')"|;
	$on_clickx = qq|onClick="return opWin('huntlist.htm','win6')"|;

print <<STATUS_TABLE;
<table border=1 width="100%" bgcolor=$t_bgcol bordercolor=$bdcol cellspacing=0>
<tr>
<td colspan=2 align=center>状態</td>
</tr><tr>
<td width=80 align=center>艦隊</td><td>$name艦隊</td>
</tr><tr>
<td width=80 align=center>積荷</td><td>全：$total　<br>現：$total_load　<br>残：$rest</td>
</tr><tr>
<td width=80 align=center>積荷詳細</td><td>$load_detail</td>
</tr><tr>
<td width=80 align=center>Ｓ・Ｅ</td><td>$food</td>
</tr><tr>
<td width=80 align=center>資金</td><td>$money G</td>
</tr><tr>
<td width=80 align=center>Ｒ・Ｓ</td><td>$sailorＲＳ</td>
</tr><tr>
<td width=80 align=center>Lv</td><td>諜報Lv：$alv　<br>戦士Lv：$plv　<br>輸送Lv：$tlv</td>
</tr><tr>
<td width=80 align=center>戦闘力</td><td>艦隊攻撃力：$atk<br>艦船攻撃力：$satk<br>アイテム攻撃力：$itm<br>防御力：$sdef</td>
</tr><tr>
<td width=80 align=center>回避率</td><td>$avoid ％ <br>指揮力：$cmd</td>
</tr><tr>
<td width=80 align=center>速度</td><td>$vector ノット (航海力：$nav)</td>
</tr><tr>
<td width=80 align=center>現在地</td><td>$p_name<br>(物価：$now_price％)</td>
</tr><tr>
<td width=80 align=center>アイテム</td><td>$item_detail</td>
</tr><tr>
<td width=80 align=center>名声</td><td>諜報：$adven<br>戦士：$piracy<br>輸送：$trade</td>
</tr><tr>
<td colspan=2 align=center>$message</td>
</tr><tr>
<td colspan=2 align=center>
STATUS_TABLE
	print qq|<a href="$listcgi?mode=player_list" $on_clickf target=_blank>[艦隊]</a>　\n|;
	print qq|<a href="$listcgi?mode=history&id=$id&ps=$F{'ps'}" $on_clickh target=_blank>[履歴]</a>　\n|;
	print qq|<a href="$listcgi?mode=event_look" $on_clicke target=_blank>[事件]<br></a>\n|;
	print qq|<a href="$listcgi?mode=mail_form&id=$id&ps=$F{'ps'}" $on_clickm target=_blank>[手紙]</a>　\n|;
	print qq|<a href="$listcgi?mode=introduce&id=$id&ps=$F{'ps'}" $on_clicki target=_blank>[Profile]</a>　\n|;
	print qq|<a href="guilds/guilds.cgi" target=_blank>[ギルド]<br></a>\n|;
	print qq|<a href="http://9017.teacup.com/rasetukuma/chat" target=_blank>[Chat]</a>　\n|;
	print qq|<a href="huntlist.htm" $on_clickx target=_blank>[賞金首]</a>\n|;
	print qq|</td></tr></table>\n|;
}

# Sub Play #
sub play {
	&set_cookie if $F{'mode'} eq 'play';
	&get_me($F{'id'});
	&get_host;
	&get_port($area,$port) if $port;
	&get_port($area,$area) if !$port;
	&ship_data;
	$last = time;
	&t_check;
	&sink;
	&header;
	&quest;
	my ($y,$x) = split(/,/,$p_locate);
	$x = int($x * $map_x + $x_rev + 0.5); #0.5は四捨五入
	$y = int($y_rev - $y * $map_y + 0.5);
	print qq|<center><table width="90%"><tbody><tr><td width="33%" valign="bottom"><iframe src="real_time/real_time.cgi" width=170 height=55 marginheight=0 frameborder=0></iframe></td><td width="34%" align="center"><img src="$img/st2.gif" border=0></TD><TD width="33%"></td></tr></tbody></table>\n|;
	print qq|<table width="90%"><tr align=center valign=top><td>\n|;
	print qq|<table width=$map_width><tr><td height=$map_height background="$img/worldmap.jpg" align=left valign=top>\n|;
	print qq|<div><span style="position:relative; top:$y; left:$x;">\n|;
	print qq|<img src="$img/pointer.gif"></span></div></td></tr><tr><td>\n|;
	&ships;
	&dis_tactics if $tactics != 4 || $moved < $last;
	print qq|</td></tr><tr><td></table><td width="40%">\n|;
	&status;
	&move_point if $last > $moved; # $port &&  $portがあれば（港にいれば）、港内移動表示
	print qq|</td><td width="30%">\n|;
	if($_[0]) {print qq|$_[0]\n<form method=$method action=$seacgi><input type=hidden name="mode" value="play">|; &id_ps; &submit_button; print qq|</form>|;}
	elsif ($point==1 && $last >= $moved )	{ require 'move.cgi'; &move_list }
	elsif ($point==3) { require 'trade.cgi'; &trade_dis('購入',$trade_line); &trade_dis('売却',$load) if $load; }
	elsif ($point==2) { require 'yard.cgi'; &shipyard }
	elsif ($point==5) { require 'bar.cgi'; &bar_meet }
	elsif ($point==4) { require 'city.cgi'; &city_top }
	elsif ($point==6) { require 'battle.cgi'; &enemy }
	elsif ($last < $moved) { &moving }
	print qq|</td></tr></table></center>\n|;
	&home_button;
	&footer;
	&set_me;
}

# Sub Start View #
sub start_view {
	&header;
	print qq|<center><table width="90%"><tbody><tr><td width="33%" valign="bottom"><iframe src="real_time/real_time.cgi" width=170 height=55 marginheight=0 frameborder=0></iframe></td><td width="34%" align="center"><img src="$img/st2.gif" border=0></TD><TD width="33%"></td></tr></tbody></table>\n|;
	&get_cookie;
	&form_table('up','',0);
	print qq|<a href="$newcgi">新規登録</a><br>３０日間アクセスなしで削除になります。<br>新規登録できない方は掲示板のほうにどうぞ。<br><a href="manual.htm" target=_blank>遊び方</a></td></tr><tr><td align=center>|;
	$on_click = qq|onClick="return opWin('$listcgi?mode=id_list','win4')"|;
	print qq|ID 【<a href=$listcgi?mode=id_list $on_click target=_blank>ID LIST</a>】<br>\n|;
	print qq|<input type=text name=id class=text size=$stx_wth value="$c_id">\n|;
	print qq|</td></tr><tr><td align=center>\n|;
	print qq|パスワード<br>\n|;
	print qq|<input type=password name=ps class=text size=$stx_wth value="$c_ps">\n|;
	print qq|</td></tr><tr><td align=center>\n|;
	&submit_button;
	print qq|<input type=hidden name=mode value="play"></center>\n|;
	&form_table('down');
	&ranking;
	&home_button;
	&footer;
}

# Sub Get Port #第一引数＝$area、第二引数＝$port(or $area)、要変更
sub get_port {
	return if $getportflag == $port && $port;
	if ($_[0] =~ /\W/) { &error('不正です') }
	@arealine = &open_dat("$datadir/$_[0]\.dat");
	($port_line) = grep {($num) = split(/<>/,$_); $num == $_[1];} @arealine;
	if (!$port_line) { &play("港データを取得できません"); exit }
	($p_num,$p_name,$p_locate,$trade_line,$p_price) = split(/<>/,$port_line);
	$getportflag = $port;
}

# Sub Trade Check #
sub trade_check {
	&ship_data;
	&fleet;
	&load_data;
	$rest = $total - $total_load - $food - $sailor;
	if ($F{'quan'} =~ /[^0-9]/) { &play("数の入力が不正です");exit }
	if (!$F{'quan'}) { &play("数の入力がありません");exit }
	if ($money < ($price * $F{'quan'}) ) { &play("所持金が足りません");exit }
	if ($rest < $F{'quan'} ) { &play("残積荷が足りません");exit }
}

# Sub Sell Check #
sub sell_check {
	if ($F{'quan'} =~ /[^0-9]/) { &play("数の入力が不正です");exit }
	if (!$F{'quan'}) { &play("数の入力がありません");exit }
}

# Sub Quest #
sub quest {
	if (!$quest_flag) { return }
	my ($qarea,$qport,$qpoint,$guide,$prog,$get) = split(/,/,$quest_line);
	if ( $port == $qport && $area == $qarea && $point == $qpoint ) {
		&msg("$guide");
		&add_record("$guide");
		$prog++;
		@content = &open_dat("$datadir/$quest_flag");
		$quest_line = $content[$prog];
		chomp($quest_line);
		undef @content;
		if (!$quest_line) {
			if ($end_quest !~ /$quest_flag/) {
				$adven += $prog * 5000;
				$aexp += $prog * 5000;
				$end_quest .= "$quest_flag,";
				if ($get) {
					my @item_check = split(/,/,$item_line);
					foreach (@item_check) { if ($_ eq $get) { $find = 1; last } }
					if (!$find) {
						$item_line = join(',' , @item_check , $get);
						&add_record("$getを入手");
						&msg("$getを入手しました")
					}
				}
			}
			$quest_flag = '';
			return
		}
		my @item_check = split(/,/,$quest_line);
		if ( $#item_check >= 4 ) {
			splice(@item_check , 4 , 0 , $prog);
			$quest_line = join(',' , @item_check);
			return
		}			
		$quest_line .= ",$prog"
	}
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

# Sub Message #
sub msg {
	return if !$_[0];
	$message = "" if $message eq '<br>';
	$message .= "<br>" if $message;
	$message .= "$_[0]\n";
}

# Sub Get Date #
sub get_date {
	($sec,$min,$hour,$day,$month,$year) = localtime($_[0]);
	$year += 1900;
	$month++;
	$date   = sprintf("%04d\/%02d\/%02d",$year,$month,$day);
}

# Sub Get Ship Data # $ship[$_][0]=画像名、[1]=攻撃力、[2]=防御力、[3]=積載量、[4]=HP、[5]=速度、[6]=名前
sub ship_data {
	undef @ship;
	for (0 .. $#ship_ind) {
		@{$ship[$_]} = split(/,/,$ship_ind[$_])
	}
}

# Sub Fleet Status #
sub fleet {
	$total = $vector = $satk = $sdef = 0;
	for(0 .. $#ship){
	  $total += $ship[$_][3];
	  $vector += $ship[$_][5];
	  $satk += $ship[$_][1];
	  $sdef += $ship[$_][2];
	}
	$vector = @ship_ind > 0 ? int( ($vector + ($nav * 0.1)) / @ship_ind ) : 0;
	$vector = ($vector * int((100 + &level($aexp))/10))/10
}

# Sub Total Load #
sub load_data {
	$total_load = 0;
	my @load_ind = split(/△/,$load);
	foreach (@load_ind) {
		($load_name,$load_quan) = split(/,/,$_);
		$total_load += $load_quan;
	}
}

# Sub Moving #
sub moving {
	$take = $moved - time;
	$take = 0 if $take < 0;
	$amount = $take == 0 ? $move_width : 1;
	$delay = ($take * 1000) / $move_width ;
print qq|<center><table width="100%"><tr><td align=center><form method=$method action=$seacgi>★到着|;
print qq|<input type=hidden name=mode value="play">\n|;
&id_ps;
&submit_button;
print <<SHIP_MOVE;
</form></td></tr><tr>
<td background="$img/$seaimg">
<marquee behavior=slide loop="1" height=$move_width direction=up scrollamount=$amount scrolldelay=$delay truespeed>
<center><img src="$img/$move_ship"></center>
</marquee>
</td></tr></table>
<FORM action="./" method="post" name="count">
	残時間<INPUT NAME="down" SIZE="10">
<SCRIPT LANGUAGE="JavaScript">
<!---
xx = $take;
function down() {
if (xx < 0)xx = 0;
sec = xx % 60;
min = ((xx - sec) / 60) % 60;
hor = (xx - min * 60 - sec) / 3600;
if (hor < 10)hor = "0" + hor;
if (min < 10)min = "0" + min;
if (sec < 10)sec = "0" + sec;
xx--;
document.count.down.value = hor+":"+min+":"+sec;
setTimeout('down()', 1000);
}
down();
//end --->
</SCRIPT>
</FORM>
</center>
SHIP_MOVE
}

# Sub Sink #
sub sink {
	if (!$port && $#ship_ind < 0) {
		&set_cookie('del');
		&header;
		print qq|<center><img src="$img/st2.gif" border=0><br><br><br>\n|;
		print qq|<font size=6 color=#FF0000>\n|;
		print qq|ゲームオーバー！<br>あなたは全滅し、<br>宇宙の藻屑となりました・・・\n|;
		print qq|</font></center>\n|;
		&home_button;
		&footer;
		unlink("$usrdir/$id\.dat");
		exit
	}
}

# Sub Submit Button #
sub submit_button {
	print qq|<input type=submit value="$sub_lbl" class=button>\n|;
}

# Sub Display Tactics #
sub dis_tactics {
	my(@t_type)=('好戦','適度','回避');
	&form_table('up','100%',1);
	print qq|戦術　　|;
	&id_ps;
	&submit_button;
	&reload;
	print qq|</td></tr><tr><td align=center valign=center>\n|;
	for($i=0;$i<3;$i++) {
		$checked = $i == $tactics  ? ' checked' : '';
		print qq|<input type=radio name=tactics value="$i"$checked>$t_type[$i] \n|;
	}
	print qq|<input type=hidden name=mode value="ch_tac">\n|;
	&form_table('down');

}

# Sub Change Tactics #
sub ch_tac {
	&get_me($F{'id'});
	if ($action ne $F{'reload'}) { &play; exit }
	$tactics = $F{'tactics'};
	if ($tactics == 4) { $moved = time + ($stop * 3600); $point = 1 }
	$action = '';
	&play;
}

# Sub Tactics Check #
sub t_check {
	if (($tactics == 3 && $#ship_ind > 1) || ($tactics == 4 && $moved < $last)) { $tactics = 1 }
	if ($tactics == 3) {
		$piracy = 0 if $piracy > 0;
		$adven = 0 if $adven > 0;
		$trade = 0 if $trade > 0;
	}
}

# Sub Move Point #
sub move_point {
	my(@in_port)=('スペースポート','スペースドック','トレードマーケット','スターベース','パブ','アタック'); # $point 海上＝0、港＝1、交易＝2、造船＝3、酒場＝4、町＝5、襲撃＝6
	print qq|<br>\n|;
	&form_table('up','100%',1);
	print qq|惑星内移動　　| if $port;
	print qq|行動　　| if !$port;
	&submit_button;
	print qq|</td></tr><tr><td align=center>\n|;
	for($i=1;$i<7;$i++) {
		$checked = $i == $point  ? ' checked' : '';
		print qq|<input type=radio name=point value="$i"$checked>$in_port[$i-1] \n|;
		$i += 4 if !$port;
	}
	&id_ps;
	print qq|<input type=hidden name=mode value="ch_point">\n|;
	&form_table('down');
}

# Sub Change Point #
sub ch_point {
	&get_me($F{'id'});
	if (time < $moved) { &play; return }
	$point = $F{'point'};
	&msg("$ms[$F{'point'}]");
	&play;
}

# Sub Restart #
sub restart {
	require 'rank.cgi';
	&get_me($F{'id'});
	unlink("$usrdir\/$id\.dat");
	&set_cookie('del');
	&start_view;
	exit;
}

# Sub Table #第一＝上or下、第二＝幅、第三＝境界
sub form_table {
if($_[0] eq 'up') {
print <<TAB;
	<center><form method=$method action=$seacgi>
	<table width="$_[1]" border="$_[2]" bgcolor=$t_bgcol bordercolor=$bdcol cellspacing=0>
	<tr><td align=center>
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

# Sub Return Button #
sub return_button {
	print qq|<center><form method=$method action=$seacgi><input type="button" value="戻る" onClick="history.back()"></form></center>\n|;
}

# Sub Home Button #
sub home_button {
	if (!$def_ho) { return }
	print qq|<center><a href=$hom_url target=$hom_tgt>$hom_lbl</a><br></center>\n|;
}

# Sub ID & Password #
sub id_ps {
	print qq|<input type=hidden name=id value="$F{'id'}">\n|;
	print qq|<input type=hidden name=ps value="$F{'ps'}">\n|;
}

# Sub Reload #
sub reload {
	$action = rand(1000) if !$reloadflag;
	print qq|<input type=hidden name=reload value="$action">\n|;
	$reloadflag = 1;
}

# Sub Level #
sub level {
	return int(5.9 * log($_[0] + 4792) - 50)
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
	print qq|<br><center>Star Traders2 GalaxcyForce Ver.1.0 <br>\n|;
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
	($secg,$ming,$hourg,$mdayg,$mong,$yearg,$wdayg,$ydayg,$isdstg) = gmtime(time + $retry*60*60) if $_[0] eq 'del';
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
