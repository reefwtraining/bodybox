N,E,L='1212','1704','2012'
Y,F,PR,ST,CU='Story_1_Young','Story_2_Fight','Lions_3_Pride','Lions_2_Street','Lions_1_Cub'
RE,RH,RR='Reef_Eyes_Anime','Reef_Half_Lion_Anime','Reef_Roar_Anime_v2'
BK,DN,JO,RU,RV,MR='ANIME_Reef_BK','ANIME_Dennis_BK','ANIME_Jorge_BK','ANIME_Run_B','ANIME_Reveal_B_fix','ANIME_MR_1'
W1,W2,W3,W4='ANIME_WO_1_Lunge','ANIME_WO_2_Bike','ANIME_WO_3_Snatch','ANIME_WO_4_MuscleUp'
A1,A2='HOL_Anime_1_Reef_and_Dennis_Tall.mp4','HOL_Anime_2_Reef_and_Jorge_Tall.mp4'
H_='HEART OF A LION'; BB='#@BODYBOXMUSIC'; TN=['*TONIGHT','#7:30 PM']
P=[]
def a(d,t,art,lines,ss,sub=H_,**k):
    s=dict(date=f'01-{d}',time=t,lines=lines,ss=ss,sub=sub,tape=True,top=1130,size=132,**k)
    if art=='c_T': s.update(cover=True,bottom=1745,size=112,raw=True,z=(1,1),sub=None,tape=False)
    if art in('half','eyes','roar',RE,RH): s['raw']=art!=RH
    if art: s['art']=art
    P.append(s)
a(10,N,RR,[H_,'*OUT NOW',BB],186,None); a(10,E,RH,['I BECAME','*WHAT I FEARED.'],106)
a(11,N,W1,['REBUILT FROM THE ASHES.','*STILL ON MY FEET.'],200.5); a(11,E,'roar',["I'M OLDER.","*I'M BOLDER."],97.5)
a(12,N,W3,["THE IRON DON'T LIE.","*THE CLOCK DON'T CARE."],52); a(12,E,F,TN,126); a(12,L,F,['ROAR THROUGH THE FIRE','*TILL IT TURNS GOLD.'],127.5,'NEW POST UP NOW')
a(13,N,W2,['I LOVE IT. I HATE IT.','*IT MADE ME.'],56); a(13,E,'half',['KING OF THIS JUNGLE.','*NEVER LIVED IN DOUBT.'],75.5)
a(14,N,RE,['HUNGER IN MY BELLY.','*LION ON THE HUNT.'],39.5); a(14,E,Y,TN,18); a(14,L,Y,['A LION FELL','*FROM THE SKY.'],23.5,'NEW POST UP NOW')
a(15,N,W4,['A MILLION REPS','*IN THE DARK.'],169.5); a(15,E,BK,["I TEACH 'EM",'*HOW TO RISE.'],174.5)
a(16,N,RV,['REBUILT THE WALLS','*AND THE MEN.'],180); a(16,E,PR,TN,176); a(16,L,PR,['WE A PRIDE,','*NOT A CREW.'],177.5,'NEW POST UP NOW')
a(17,N,PR+'_b',['THE PRIDE IS WATCHING.','*SO I RISE.'],149); a(17,E,F+'_b',['EVERY SCAR','*IS A LESSON.'],110.5)
a(18,N,BK,['THE CHALK','*IS MY WITNESS.'],102.5); a(18,E,Y+'_b',['THE BAR FEELS HEAVY.','*PUSH IT UP.'],82.5)
a(19,N,MR,['HATE THAT 5 AM.','*IT MAKES ME WHOLE.'],99.5); a(19,E,ST,TN,100); a(19,L,ST,['BITE THE BULLET','*AND ATTACK.'],97.5,'NEW POST UP NOW')
a(20,N,RH,['LIKE DANIEL IN THE DEN.',"*AIN'T SCARED OF CLAWS."],104.5); a(20,E,ST+'_b',['BUILT ON DISCIPLINE.','*YOUR BEST OVER EXCUSES.'],108.5)
a(21,N,DN,['CONCRETE FLOOR, ONE BAR.','*A DREAM ON THE WALL.'],47); a(21,E,CU,TN,43); a(21,L,CU,['DENNIS BUILT THE DEN.','*THE LION WAS BORN.'],43.5,'NEW POST UP NOW')
a(22,N,CU+'_b',['I WAS A CUB','*WITH A CROWN.'],32.5); a(22,E,Y,['EVERY LION GETS TIRED.','*I RISE THROUGH IT ALL.'],146)
a(23,N,W3,['FROM A GARAGE','*TO THE PODIUM.'],166); a(23,E,None,TN,43,clip=A1,at=0); a(23,L,None,['*OUT NOW',BB],44,clip=A1,at=3.8)
a(24,N,PR,['TEAM BODYBOX.','*HEART OF A LION.'],213,None); a(24,E,W2,['MY ENEMY.','*MY FRIEND.'],71)
a(25,N,'half',["THE CROWN DON'T SIT EASY.",'*I WEAR IT WITH PRIDE.'],182.5); a(25,E,JO,['RISE. ENDURE.','*BUILD UP. INSPIRE.'],153)
a(26,N,MR,['LOVE THE SPORT.','*SAME FIRE INSIDE.'],184); a(26,E,None,TN,157,clip=A2,at=0); a(26,L,None,['*OUT NOW',BB],159,clip=A2,at=2.4)
a(27,N,RU,['LIFT TOGETHER.','*WALK THROUGH THE FIRE.'],159); a(27,E,'c_T',['*KEEP DOING','#GREAT THINGS'],203.5)
a(28,N,W1,["I DON'T KNOW",'*HOW TO FOLD.'],186,arts=[W1,W2,W3,W4],cut=1.875); a(28,E,W4,TN,63); a(28,L,RR,[H_,'*OUT NOW',BB],208.5,None)
for i,q in enumerate(P):
    if q['time']==L: q['z']=(1.10,1.0)
    q['id']=300+i;q['out']=f"HOL_{q['date']}_{q['time']}.mp4"
