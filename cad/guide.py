"""Assembly guide (PDF). guide.py [out.pdf]"""
import sys,os,json; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from pdfkit import *
import programs as pr
OUT=ROOT+'/out/'; LAY=json.load(open(OUT+'layout.json')); PL={int(k):v for k,v in json.load(open(OUT+'plates.json')).items()}; CNT=json.load(open(OUT+'counts.json'))      # counts.json: name -> [number, colour], written by guide_data.py
hm=lambda t: '%d h %02d'%(t//3600,t%3600//60)
NAME={'side_plate_power':'Side plate, crank side','side_plate_far':'Side plate, far side','outer_plate':'Outer plate','tie_long':'Long tie','tie_short':'Post','wedge':'Wedge','prop':'Prop','deck':'Deck','bridge':'Bridge','gate_power':'Gate, crank side','gate_far':'Gate, far side','slider':'Slider','hook':'Hook','cam_disc':'Cam disc','guide_roller':'Guide roller','slider_roller':'Slider roller','rod_cap':'Rod cap','crank_spacer':'Crank spacer','crank_roller':'Crank roller','crank_washer':'Washer 22','hook_roller':'Hook roller','cam_roller':'Cam roller','equaliser_bar':'Equaliser bar','eq_pinion_power':'Small gear, crank side','eq_pinion_far':'Small gear, far side','bushing_plate':'Bushing A','bushing_outer':'Bushing B','bushing_thin':'Bushing C','crank_tube':'Crank tube','hex_washer':'Washer 24','gear_crank':'Gear C','gear_D1':'Gear 1','gear_D2':'Gear 2','sleeve_6.8':'Sleeve 6.8','sleeve_12.2':'Sleeve 12.2','sleeve_20.2':'Sleeve 20.2','sleeve_27.2':'Sleeve 27.2','sleeve_36.0':'Sleeve 36','sleeve_55.6':'Sleeve 55.6','crank_arm':'Crank arm','grip':'Grip','grip_cap':'Grip cap','drum_tube':'Drum tube','recentre_disc':'Centring disc','mid_lock':'Mid lock','carrier_D1':'Carrier 1','carrier_D2':'Carrier 2','collar_8':'Collar','geneva_driver':'Belt driver','geneva_wheel':'Belt wheel','spacer_27.6':'Spacer 27.6','spacer_1.2':'Spacer 1.2','belt_tube':'Belt tube','idler_tube':'Idler tube','sprocket_O':'Plate O','sprocket_I':'Plate I','spring_washer':'Spring washer','drum_washer':'Washer 30','star':'Star','tape_gear':'Tape gear','move_lever':'M lever','recentre_arm':'Centring arm','fork':'Fork','strip_1':'Short spring strip','strip_8':'Long spring strip','lever':'Lever','tape_segment':'Tape segment','tape_cap_start':'Start cap','tape_cap_end':'End cap','bowtie':'Bow tie','bell_stand':'Bell stand','bell_hammer':'Bell hammer','catch':'Catch','link_I':'Inner link','link_O':'Outer link','bar':'Bar','test_0':'Test key 0','test_1':'Test key 1','test__':'Test key blank','test_01':'Test key 0 or 1','test_0_':'Test key 0 or blank','test__1':'Test key 1 or blank','write_0':'Write key 0','write_1':'Write key 1','write__':'Write key blank','bell_key':'Bell key','fit_chip':'Chip with holes','fit_cell':'Test cell','fit_bar':'Piece of a bar','fit_tube':'Piece of tube','fit_tie':'Piece of tie'}
SMALL=lambda n: n.replace('Side plate, ','Side plate,<br/>').replace('Small gear, ','Small gear,<br/>')
B=lambda t: '<b>%s</b>'%t
def pic(n): return OUT+'steps/%s.png'%n
def labs(n):
    f=OUT+'steps/%s.json'%n; return json.load(open(f))['labels'] if os.path.exists(f) else []
# ---------------------------------------------------------------- steps. parts: (name,count) printed, ('#d x l',count) steel, ('o3',n) balls
STEPS=[]
def step(title,sub,parts,pics,text,check=None,care=None,note=None,mark=None,cols=2,side=None): STEPS.append(dict(title=title,sub=sub,parts=parts,pics=pics,text=text,check=check,care=care,note=note,mark=mark,cols=cols,side=side))
step('Posts','Five posts will carry the outer plate. For now they are the feet on which you build the machine lying down.',
 [('side_plate_power',1),('tie_short',5),('wedge',5),('prop',2)],[[('posts_a',1,'1–2'),('posts_b',1,'3–4')]],
 ['Lay the crank-side plate on two books, the side with the long groove facing down.',
  'Push the five posts into the square holes A to E, the end with the dot first. On post E the dot must look towards the groove end of the plate, because the catch will sit on this post. The other four may go in any way round.',
  'Turn everything over. The plate now stands on its posts. Put the two black props under the end with the groove.',
  'Tap a wedge through the slot of every post, thin end first. The slots of A, C and E run towards the groove end: put these wedges in from that side.'],
 check='No post wobbles. When the machine stands up later, the wedges in A, C and E have their thick end on top and cannot fall out.')
step('Left drum shaft','Two drums with a pin each move the tape. This is the left one, shaft 2.',
 [('drum_tube',1),('bushing_plate',1),('sleeve_20.2',1),('carrier_D2',1),('mid_lock',1),('sleeve_12.2',1),('collar_8',1),('#8x212',1),('#5x11',1)],[[('d2_row',1,'')],[('d2',1,'5')]],
 ['Press the 5 × 11 pin into carrier 2 as far as it goes.',
  'Push the 212 mm rod into the open end of the drum tube until it stops. 108 mm stick out.',
  'Slide the parts over the rod onto the tube in the order of the row picture. The rib in every hole fits the groove of the tube, so no part can sit turned.',
  'Press the collar onto the rod until it touches the end of the tube.',
  'Lower the shaft, tube first, into the big hole near the edge of the plate.'],
 check='The pin of the carrier points to the thin blue disc. The shaft turns easily in the plate.')
step('Right drum shaft and star','Shaft 1 is built the same way, with the red centring disc on it. The star goes between the two shafts.',
 [('drum_tube',1),('bushing_plate',1),('recentre_disc',1),('sleeve_20.2',1),('mid_lock',1),('carrier_D1',1),('collar_8',1),('star',1),('#8x212',1),('#5x11',1),('#5x166',1)],[[('d1_row',1,'')],[('d1',1.25,'3'),('star_close',1,'4')]],
 ['Build the shaft like the first one, in the order of the row picture. The open side of the red disc looks to the middle of the machine. The pin of carrier 1 again points to the thin blue disc.',
  'Put the star on the 166 mm rod. It must slide and turn by its own weight.',
  'Hold the shaft and the star together and lower them into the plate: the tube into the big hole, the rod of the star into the small hole between the shafts.',
  'The square tube of the star points up.'],
 check='Lift the star with a finger to the height of the two thin blue discs and turn it until it slips between them. There it cannot turn, even when you turn the shafts. When you let go it drops a little. That is fine for now.')
step('Belt drums','The long drum is driven and pulls the belt, the short one only turns along.',
 [('belt_tube',1),('bushing_thin',1),('idler_tube',1),('sprocket_O',4),('sprocket_I',4),('sleeve_55.6',4),('spring_washer',4),('drum_washer',3),('#8x216',1),('#8x166',1)],[[('dr_row',1,'')],[('id_row',1,'')]],
 ['Push the 216 mm rod through the long tube until it sticks out 4.6 mm at the end with the three small ridges inside.',
  'Slide the parts on in the order of the upper row. The flat side of every red plate looks outwards, away from the middle. The small peg of plate O goes into the hole of plate I.',
  'The two blue spring washers sit in the middle, bumps facing each other. They press the plates against the side plates later. That is the brake of the belt.',
  'Build the idler in the order of the lower row. Its 166 mm rod is loose and sticks out 7 mm at both ends.',
  'Lower both drums into the plate as shown: the long tube into the big hole, the idler rod into its blind hole.'],
 check='Press on the top of a drum. It gives about 2 mm and springs back.',cols=1,side=('drums','5'))
step('Equaliser bar and long ties','The black bar ties the two gates together, so that they fall and rise as one.',
 [('equaliser_bar',1),('bushing_plate',1),('tie_long',4)],[[('ties',1,'')]],
 ['Push bushing A onto the black bar, wide rim towards the middle, until 7 mm of the bar stick out of the bushing.',
  'Stand the bar in its hole.',
  'Stand the four long ties in their square holes. The slots of the two ties next to the groove run towards the groove end. The slots of the two ties at the other end run sideways.'],
 check='The bar turns in the plate. The ties only stand in their holes; they get their wedges in step 9.')
step('Deck with the state levers','The deck carries the tape, the two state levers S1 and S2, and the move lever M.',
 [('deck',1),('strip_1',2),('lever',2),('tape_gear',1),('o3',2),('#4x18.5',2)],[[('cell',1,'1–4'),('deck',1.12,'5–6')]],
 ['Lay the deck flat on the table. Turn a short spring strip so that the side with the small hollow is up. Slide it into a state cell, the hollow first, until it clicks behind the two small bumps.',
  'Put a 3 mm ball into the hollow.',
  'Press a lever down into the cell. Its flat side looks to the side where the strip went in. All levers of the machine stand this way.',
  'Push the 18.5 mm rod through the cell and the lever and tap it in until it is flush. Do the same with the other state cell.',
  'Put the red tape gear into its slot in the deck. It fits either way round.',
  'Hold the gear and lower the deck: its two short tenons go into the plate, and the square tube of the star goes through the gear.'],
 check='Both levers click into three positions and stay there. The star slides up and down in the gear.')
step('Bridge and move rocker','Three parts on two rods. A write key tips the M lever, the fork then slides the star to one of the drums.',
 [('bridge',1),('strip_1',1),('move_lever',1),('fork',1),('recentre_arm',1),('o3',1),('#4x100.5',1),('#4x86',1)],[[('bridge',1,'1'),('rocker',1.25,'2–5')],[('rocker_parts',1.5,''),('rocker_done',1,'5')]],
 ['Put the yellow bridge into its hole in the plate and into the slot in the deck.',
  'Slide the last short strip into the third cell, hollow up. A dab of grease keeps the 3 mm ball in the hollow while the machine is lying on its side.',
  'Put the M lever into the cell, its flat side to the strip side.',
  'Lift the star to the height of the thin blue discs. Put the fork over it. Put the nose of the centring arm into the groove of the red disc.',
  'Push the 100.5 mm rod through the bridge, the fork, the arm and the M lever into the last wall. Push the 86 mm rod through the second holes of the three parts.'],
 check='The M lever clicks into three positions. When you tip it, the star moves along between the two drums, and it comes back when you tip the lever back.')
step('Far side plate','The second side plate closes the frame. Take your time: many ends have to find their holes.',
 [('side_plate_far',1),('bushing_plate',1),('wedge',8)],[[('far',1,'1–3'),('far_wedges',1,'4')]],
 ['Push the last bushing A onto the black bar, wide rim down, until 7 mm of the bar stick out.',
  'Lower the plate, groove down. Start with the two long ties next to the groove, then the drums, then the ties at the other end, the deck and the rods. Do not force it. If it stops, look which end stands beside its hole.',
  'Press the plate down. The spring washers push back: they are squeezed by about 1.7 mm.',
  'Tap in the eight wedges you can reach, thin end first: two at the groove end, four at the deck, two at the lower ties.'],
 check='Every slot is fully filled by its wedge. All shafts still turn by hand. The two belt drums turn with a light drag; that is the brake.')
step('Stand it up','The frame now stands on its own feet. Six more wedges make it stiff.',
 [('wedge',6)],[[('upright',1,'')]],
 ['Stand the machine on its feet. Take away the props.',
  'Tap in the last six wedges on the crank side: two at the top, two at the deck, two at the lower ties.',
  'Look at the machine from the crank side. From now on, left and right in this guide are your left and right when you stand here.'],
 check='The frame stands flat on the table and does not twist when you push a corner. If it rocks, loosen the wedges of the lower ties, press the frame down on the table and tap them in again.')
step('Bell','A bell key on a bar lifts the hammer; it falls back on the steel rod.',
 [('bell_stand',1),('bell_hammer',1),('#5x90',1),('#4x13.5',1),('#8x14.5',1),('o5',1)],[[('bell_parts',1,'1–3'),('bell',1.15,'4')]],
 ['Press the 8 × 14.5 rod into the ring of the hammer. Press the 5 mm ball into the hollow below it, with a drop of superglue.',
  'Put the hammer between the walls of the tower and push the 13.5 mm rod through.',
  'Lay the 90 mm rod into its two saddles. It must lie loose, or it will not ring.',
  'Press the stand onto the two round pegs of the deck. The tower with the hammer is next to the M lever.'],
 check='Lift the head of the hammer 1 cm and let go. It falls back by itself and the rod rings.')
step('Prepare the gates','The gates are the two blue plates that carry a rule down to the levers and up again. They fall by their own weight.',
 [('gate_power',1),('gate_far',1),('#8x19',1),('#8x14.5',1),('#5x95',2),('#4x95',2)],[[('gates_pins',1,'1'),('gate_rods',1,'2')]],
 ['Crank-side gate: press the 19 mm rod into the middle hole as far as it goes. Press the 14.5 mm rod into the hole of the ear until it is flush at the back. Both stick out 8.7 mm.',
  'Far gate: press the four left-over rods into its four grooves. They only add weight, but the gate needs it. If a rod is loose, use a drop of superglue. If your left-overs are shorter than 95 mm, take what you have.'],
 care='The four rods in the far gate are not decoration. With them the gates still fall when the guides rub four times more than expected. Without them that margin is gone.')
step('Hang the gates','Each gate runs on two rollers. A small gear on either side joins it to the black bar.',
 [('guide_roller',4),('eq_pinion_power',1),('eq_pinion_far',1),('rod_cap',3),('#5x198',1),('#5x207',1)],[[('gates_p',1,'1–4'),('gates_f',1,'5')]],
 ['Push the two rods through both plates from the crank side, the 198 mm rod on top, the 207 mm rod at the bottom, until 13 mm stick out on the far side.',
  'Crank side: put a roller on each rod, the wide rim to the plate.',
  'Put the gate over the rollers and the small gear on the black bar at the same time. The dot of the gear looks at you and points to the teeth of the gate.',
  'Press a rod cap on the upper rod, its wide side to the gate. The lower rod gets its cap in step 13.',
  'Far side: the same with the other gate and the other small gear, but with caps on both rods. While you push the gear on, hold both gates at the top.'],
 check=B('Drop test.')+' Lift both gates to the top and let go. They must fall to the bottom by themselves, together and without a stop, also when you tip the machine by 45°. In the top position the channel of each gate lines up with the long groove of its side plate. If the channels are 6 mm apart, one small gear sits one tooth off.')
step('Slider and hook','The slider goes up and down with the crank. The gate only follows it down if the rule fits: then the hook grips.',
 [('slider',1),('hook',1),('hook_roller',1),('cam_roller',1),('crank_spacer',1),('crank_roller',1),('slider_roller',1),('rod_cap',1),('crank_washer',1),('#5x14',1),('#5x23',1),('#8x72.5',1)],[[('slider_parts',.8,'1–2'),('slider_a',1.15,'3'),('slider_b',1.15,'4–5')]],
 ['Press the 14 mm rod into the slider as far as it goes. Put the cam roller on it, its small collar to the slider.',
  'Press the 23 mm rod into the hook until it is flush at the outside. Put the hook roller on the long end.',
  'Press the 72.5 mm rod into the 8 mm hole in the middle of the plate as far as it goes. Put the spacer and then the crank roller on it, rim to the plate. Put the slider roller on the lower gate rod.',
  'Put slider and hook on together: the eye of the hook goes over the upper pin of the gate, the hook roller goes into the crooked slot in the plate, the slider goes over the two rollers.',
  'Press the last rod cap on the lower rod. Put the washer 22 on the thick rod.'],
 check='Hold the gate up and pull the slider down: it goes alone, the hook stays out. Now let the gate go down with it: after about 1 cm the hook swings under the nose of the slider and holds it.')
step('Cam disc and drive gears','The groove in the red disc moves the slider. Gears 1 and 2 turn the two tape drums.',
 [('spacer_27.6',1),('sleeve_27.2',2),('sleeve_36.0',1),('cam_disc',1),('crank_tube',1),('hex_washer',1),('gear_crank',1),('gear_D1',1),('gear_D2',1),('#5x56.5',1)],[[('crank_row',1.25,'2'),('gears_a',1,'1'),('gears_b',1.05,'3–4')]],
 ['Press the 56.5 mm rod into the small hole to the upper left of the crank as far as it goes and put the 27.6 mm spacer on it. Put the sleeves 27.2 on the two drum tubes and the sleeve 36 on the belt tube.',
  'Slide the cam disc, the washer 24 and gear C onto the crank tube. The notch for the crank pin is at the free end of the tube. The letter C looks at you, the groove of the disc looks to the machine.',
  'Push this set onto the thick rod. The roller of the slider goes into the groove of the disc. The notch of the tube is on top.',
  'Put gears 1 and 2 on the drum tubes, letters towards you. The dots must meet, see step 16.'],
 check='One dot on gear C meets the one dot on gear 1. The two dots of gear 1 meet the two dots of gear 2.')
step('Belt wheel','One turn of the crank moves the belt by exactly one bar. In between, the wheel is locked.',
 [('geneva_driver',1),('geneva_wheel',1),('collar_8',1),('spacer_1.2',1),('sleeve_6.8',3),('#5x13.5',1)],[[('gears_c',1.1,''),('marks',1,'')]],
 ['Press the 13.5 mm rod into the belt driver as far as it goes.',
  'Hold driver and wheel together: the round disc of the driver lies in a hollow of the wheel. The letter G looks at you.',
  'Push both on at the same time. The three dots of the driver meet the three dots of gear C.',
  'Press the collar on the rod of the belt drum. Put the 1.2 mm spacer on the rod of the driver and the three sleeves 6.8 on the tubes of gears C, 1 and 2.'],
 check='The wheel cannot be turned by hand: the driver locks it.')
step('Check the marks','These marks set the timing of the whole machine. If one tooth is off, the tape moves at the wrong moment and the crank jams.',
 [],[[('marks',1,'')],[('mark1',1,'1  Gear C and gear 1'),('mark2',1,'2  Gears 1 and 2'),('mark3',1,'3  Gear C and belt driver')]],
 ['Turn the crank tube until its notch is on top. This is the rest position.',
  'Compare with the pictures: one dot meets one dot, two meet two, three meet three.',
  'If a pair is wrong, pull off the outer gear of the pair, turn it and push it on again. The rib in the hole allows only one position on the shaft, so turn the shaft with it.'],
 check='All three pairs of dots meet at the same time, with the notch on top.',mark='marks')
step('Outer plate','It carries the outer ends of the shafts. The catch keeps the crank from turning backwards.',
 [('catch',1),('bushing_outer',3),('outer_plate',1),('wedge',5)],[[('outer',1.05,'1–3'),('outer_w',1,'4')]],
 ['Slide the catch over post E, the upper left one. Its thin leaf is on your side and points down to gear 2.',
  'Put bushings B on the three tubes, wide rim to the gears.',
  'Push the outer plate over the five posts and the three bushings. The rod of the belt driver goes into the blind hole at the top.',
  'Tap in the last five wedges.'],
 check='Turn the crank tube by hand a little to the right (clockwise): the catch clicks over the teeth. To the left it stops after a few degrees.')
step('Crank','The cross pin locks the arm to the tube.',
 [('crank_arm',1),('grip',1),('grip_cap',1),('#8x55',1),('#4x30',1)],[[('crank',1,'')]],
 ['Press the 55 mm rod into the arm until it is flush at the back. Slide the grip on. Press the red cap on the end of the rod. The grip must turn freely.',
  'Put the arm on the crank tube, the arrow towards you. The arm points up when the notch of the tube is on top.',
  'Push the 30 mm pin across through the arm and the notch.'],
 check='The arm sits firm on the tube and points up in the rest position.')
step('First turns, still empty','Before the tape and the belt go in, let the machine run without a load. Every fault is easy to see now.',
 [],[[('empty1',1,'2'),('empty2',1,'3')],[('empty3',1,'4'),('empty4',1,'5')]],
 ['Turn the crank slowly to the right, always in the direction of the arrow. Feel for hard spots. One turn has three parts: gates down, gates up, belt and tape.',
  'First third: the slider goes down. The gates follow by their own weight all the way, because no rule holds them up. The hook grips and the slider pulls them to the bottom.',
  'Second third: the gates go up again.',
  'Last third: the belt wheel makes one eighth of a turn. The M lever stays upright, and the star stays where it is.',
  'Turn until the arm points to the right. Tip the M lever by hand, towards the crank or away from it, and finish the turn: the star makes a quarter turn, and the red tape gear with it. At the start of the next turn the lever is pushed back to the middle.',
  'Do 20 turns. It gets smoother.'],
 check='No hard spot. The gates never hang behind the slider. The M lever always comes back to the middle. If something is wrong, look at the page “If something goes wrong”.')
step('Tape','Two segments of eight cells make a tape of 16 symbols.',
 [('tape_segment',2),('strip_8',2),('lever',16),('tape_cap_start',1),('tape_cap_end',1),('bowtie',6),('o3',16),('#4x333',1)],[[('tape_parts',1,'2–3')],[('tape',1,'4'),('tape_under',1,'1 and 5')]],
 ['Lay the two segments end to end, upside down, and press two bow ties into the joint. Turn the tape over.',
  'Turn the long spring strips so that the side with the hollows is up. Put a ball into every hollow and slide the strips in, one behind the other. The end where the last hollow is close to the edge goes in first. The second strip sticks out a little.',
  'Put the 16 levers into the cells. All flat sides look to the end where the strips went in.',
  'Push the 333 mm rod through from the same end. Press each lever down on its ball so that the rod can pass.',
  'Put the start cap (with the deep pocket) on the end where the strip sticks out, and the end cap on the other end. Press in the last four bow ties.'],
 check='Every lever clicks into three positions. Turn the tape upside down and shake it: no lever moves.')
step('Load the tape','The tape goes in from the right, end cap first.',
 [],[[('tape_in',1.2,''),('levers',1,'')]],
 ['Turn the crank to the rest position. Set all levers of the tape upright.',
  'Slide the tape into the lane of the deck from the right until its rack touches the tape gear.',
  'Turn the crank until the arm points to the right. Now push the M lever away from the crank by hand and finish the turn. The gear pulls the tape in by one cell. On the first turn push the tape lightly from the right.',
  'Repeat until the cell you want stands between the two gates, in line with S1 and S2.',
  'To move the tape the other way, tip the M lever towards the crank instead.'],
 check='After every turn a lever of the tape stands exactly in line with S1 and S2. It may be about 1 mm off to either side.',
 note='A lever that leans to the crank is a 0. Upright is blank. Leaning away from the crank is a 1. The four cells on the left never come under the gates: they only carry the rack that moves the tape. So 12 cells can be used.')
step('Put keys on the bars','One bar is one rule. Blue keys test, red keys write, the yellow key rings the bell.',
 [('bar',24),('test_0',12),('test_1',18),('test__',6),('test_01',6),('test_0_',6),('write_1',18),('write_0',18),('write__',6),('bell_key',6)],[[('keys',1,'')]],
 ['Bend the frame of every blue key once by hand, a few millimetres each way. This breaks loose any strings from printing.',
  'Hold the bar with the letters up and the B on your left. Blue keys slide in from the front, red and yellow keys from the back. Push until they click.',
  'The letters on the bar name the lanes: B bell, M move, T tape, S2 and S1 state.',
  'Take the first program from page {programs}. The keys on this page are the set for “Add one”: six bars of each of its four rules.'],
 check='A key does not fall out when you shake the bar. You need your thumb to push it out again.',mark='keys')
step('Belt: the first links','Links and bars go in one after the other, through the loading slot. In the pictures the crank-side plate is left out.',
 [('link_I',24),('link_O',24)],[[('chain',.8,'1'),('belt1',1,'2')],[('belt2',1,'3'),('belt3',1,'5')]],
 ['This is how it goes together: every bar stands in a pair of links, legs up. The pins of the black links go through the holes of the cream links and run in the long groove of the plate.',
  'Crank in the rest position, S1 and S2 upright. A little right of the middle the long groove is open at the top: this is the loading slot. Take a cream, a black and a cream link, pins through the holes, and push them from the inside into the groove, the first cream link at the slot. Do the same on the other side.',
  'This first cream pair stays without a bar until the end. Push both chains to the right by one link. Now the black pair stands at the slot: let the first bar down from above, letters up, B next to the crank.',
  'Push the belt on by one link. A cream pair without a bar is at the slot.',
  'Before this pair gets its bar, add the next links on both sides: put the left pin of a black link through the right hole of a new cream link and push both from the inside into the groove. The right pin of the black link goes through the free hole of the cream link at the slot. Then let the bar down.'],
 check='The bars stand in the order of the program, rule 1 in front. All show the B on the crank side.',mark='belt')
step('Belt: go round and close','Repeat until the belt has gone all the way round.',
 [],[[('belt4',1,'')],[('belt5',1,'4')]],
 ['Go on in the same way: push by one link, let a bar into the black pair, push by one link, add the next links, let a bar into the cream pair.',
  'The front end goes round the right drum and comes back below. After 15 links it reaches the long drum. Push lightly from behind and turn the crank: the teeth take the belt.',
  'From here on you do not push any more. One turn of the crank moves the belt by one link. Stop in the rest position each time to add links and bars.',
  'When the first cream pair arrives on the left of the slot, one black pair is missing. Push it in from the inside: one pin goes through the last cream link, the other through the first one. The belt is closed.',
  'Three pairs are still without a bar. They pass the slot one after the other: put in the last three rules.'],
 check='All 24 bars show their letters in the same order, B next to the crank. A full lap of 24 turns runs without a hard spot.',
 note='To open the belt again, go backwards: take out the bar of a black pair and the bars of both its neighbours at the slot. Turn on for almost a lap, until the black pair stands one place left of the slot, and pull its two links inwards.',mark='belt2')
# ================================================================ page builders
PC,SC=CNT['parts'],CNT['steel']
def fmt(v): return ('%g'%v)
def part_cell(d,item,x,y,w,h=58):
    """one entry of a parts box"""
    k,n=item
    if k[0]=='#': a,l=[float(v) for v in k[1:].split('x')]; d.rod(a,l,x+6,y+17,w-12); nm='Rod %s × %s'%(fmt(a),fmt(l))
    elif k in('o3','o5'): d.ball(x+w/2,y+17,2.6 if k=='o3' else 4.2); nm='Ball %s mm'%k[1:]
    else: d.image(OUT+'thumbs/%s.png'%k,x+4,y-1,w-8,36,pad=2,dpi=260,mul=PB); nm=NAME[k]
    d.text('<b>%d×</b> %s'%(n,nm),x+1,y+36,w-2,st(7.1,8.6,align=1))
def parts_box(d,items,x,y,w,draw=True):
    per=8; rows=[items[i:i+per] for i in range(0,len(items),per)]
    if len(rows)>1 and len(rows[-1])<3: per=(len(items)+1)//2; rows=[items[i:i+per] for i in range(0,len(items),per)]
    h=len(rows)*60+10; cw=min((w-16)/per,78.)
    if draw:
        d.box(x,y,w,h,PB,10)
        for j,r in enumerate(rows):
            x0=x+(w-cw*len(r))/2
            for i,it in enumerate(r): part_cell(d,it,x0+i*cw,y+8+j*60,cw)
    return h
def pics_row(d,row,x,y,w,h):
    tot=sum(p[1] for p in row); gap=12; xx=x
    for n,k,tag in row:
        ww=(w-gap*(len(row)-1))*k/tot; L=labs(n); isrow=bool(L) and len(L[0])>3
        if isrow: row_pic(d,n,L,xx,y,ww,h)
        else:
            lh=16 if (tag and not tag[0].isdigit()) or n=='belt4' else 0; bx,_=d.image(pic(n),xx,y+lh,ww,h-lh,labels=[]); 
            put_labels(d,n,L,bx)
            if tag:
                if lh: d.label(tag,xx+ww/2,y+9,9.5,'Rubik-M',INK,'c')
                else: tw=pdfmetrics.stringWidth(tag,'Rubik-B',9)+12; d.box(xx,y,tw,16,BLU,8); d.label(tag,xx+tw/2,y+11.3,9,'Rubik-B','#ffffff','c')
        xx+=ww+gap
def put_labels(d,n,L,bx):
    im,b=d.picture(pic(n),[],8,True); k=bx[2]/im.size[0]; Q=[(t,bx[0]+(u-b[0])*k,bx[1]+(v-b[1])*k) for t,u,v in L]
    if n=='posts_a': [d.badge(t,u,v-6,7.5,INK) for t,u,v in Q]
    elif n=='levers': [d.label({'0':'0','_':'blank','1':'1'}[t],u,v+13,10.5,'Rubik-B',INK,'c') for t,u,v in Q]
    elif n=='rocker_parts': [d.label(t,u+(18 if '100' in t else -6 if 'Rod' in t else 0),v+(14 if '100' in t else -13 if 'Rod' in t else 12),8.2,'Rubik-M',INK,'c') for t,u,v in Q]
    elif n=='marks':
        for t,u,v in Q: d.c.saveState(); d.c.setStrokeColor(HX(RED)); d.c.setLineWidth(1.6); d.c.circle(u,H-v,19*k*4.2,stroke=1,fill=0); d.c.restoreState(); d.badge(t,u+19*k*4.2*.78,v-19*k*4.2*.78,7,RED)
    elif n=='belt1': t,u,v=Q[0]; d.pill('Loading slot',u+56,v+30,u+2,v-2)
    elif n=='belt4':
        M_={t:(u,v) for t,u,v in Q}; u,v=M_['Loading slot']; d.pill('Loading slot',u+8,bx[1]-6,u,v+4); u,v=M_['Long drum']; d.pill('Long drum',u+74,v-4,u+6,v-1); u,v=M_['Front end']; d.pill('Front end',u-20,v+44,u,v+3)
def row_pic(d,n,L,x,y,w,h):
    """parts in a row with letters above and the names below"""
    names=[(q[0],q[1],q[2],q[3]) for q in L]; txt=' &nbsp; '.join('<b>%s</b>&nbsp;%s'%(chr(97+i),q[0].replace(' x ',' × ').replace('Recentring','Centring').replace('Geneva','Belt')) for i,q in enumerate([z for z in names if z[0]])); th=d.height(txt,w,st(8.4,11.4)); bx,f=d.image(pic(n),x,y+15,w,h-15-th-5,pad=4,valign='c'); i=0; im,b=d.picture(pic(n),(),4,True); top=bx[1]-7
    for q in names:
        if not q[0]: continue
        u,v=f(q[1],q[3]); d.line(u,top+6,u,max(top+7,v-1.5),'#a8a59a',.6); d.badge(chr(97+i),u,top,6.3,INK,'#ffffff',8.4); i+=1
    d.text(txt,x,bx[1]+bx[3]+5,w,st(8.4,11.4,align=1))
def render_step(d,i,s):
    y=d.page(s['title'],num=i,sub=s['sub'],color=YEL,mark=s['mark'] or 'step%d'%i); 
    if s['parts']: y+=parts_box(d,s['parts'],ML,y,CW)+12
    T_=[t.format_map(d.toc_refs) if '{' in t else t for t in s['text']]; tail=0
    for k in('check','care','note'):
        if s[k]: tail+=d.check(s[k],ML,0,CW,k,draw=False)+8
    side=s['side']; tw=CW*.55 if side else CW; th=d.bullets(T_,ML,0,tw,draw=False,cols=s['cols']); ph=BOT-y-th-tail-16; R_=s['pics']; hs=[]
    isrow=[bool(labs(r[0][0])) and len(labs(r[0][0])[0])>3 for r in R_]; fix=sum((92 if len(r)==1 else 0) for r,q in zip(R_,isrow) if q and len(r)==1); free=ph-fix-10*(len(R_)-1); nf=sum(1 for r,q in zip(R_,isrow) if not(q and len(r)==1)) or 1
    for r,q in zip(R_,isrow):
        h=92 if (q and len(r)==1) else min(free/nf if not any(z[0] in('marks','belt4') for z in r+R_[0]) else (free*.6 if r[0][0] in('marks','belt4') else free*.4),430.); pics_row(d,r,ML,y,CW,h); y+=h+10
    y=max(y+4,BOT-th-tail-(22 if ph>430 else 0)) if False else y+4
    if side: q=max(d.bullets(T_,ML,y,tw,cols=s['cols']),0); pics_row(d,[(side[0],1,side[1])],ML+tw+14,y,CW-tw-14,min(max(q,250),BOT-y-tail-8)); y+=min(max(q,250),BOT-y-tail-8)+6
    else: y+=d.bullets(T_,ML,y,CW,cols=s['cols'])+6
    for k in('check','care','note'):
        if s[k]: y+=d.check(s[k],ML,y,CW,k)+8
    if y>BOT+6: print('step',i,s['title'],'overfull by %.0f'%(y-BOT))
# ---------------------------------------------------------------- front matter
def cover(d):
    d.page(); c=d.c; d.box(0,0,W,H,YEL,0); d.text('Turing machine',ML,52,CW,st(50,54,'Rubik-B')); d.text('Assembly guide',ML+2,112,CW,st(21,26,'Rubik-M'))
    d.box(ML-10,158,CW+20,540,'#ffffff',22); d.image(pic('program'),ML,168,CW,520)
    x=ML
    for t in('24 rules','3 symbols','16 tape cells','one crank','no screws, no springs, no bearings'):
        w=pdfmetrics.stringWidth(t,'Rubik-M',10.5)+20; d.box(x,722,w,24,INK,12); d.label(t,x+w/2,738,10.5,'Rubik-M','#ffffff','c'); x+=w+7
    d.text('For a Bambu P1S, PLA and three steel rods. Everything in this guide was tested by computer simulation. It has not been printed yet, so please start with the fit test.',ML,760,CW-60,st(10,14.4,'Rubik-R'))
def first(d):
    y=d.page('Read this first',mark='Read this first')
    a=[('What it does','You turn the crank, the machine computes. One turn tries one rule. If the rule fits the state and the symbol on the tape, the same turn writes the new symbol, sets the new state and moves the tape. If it does not fit, nothing happens, and the next rule is tried on the next turn.'),
       ('What has been tested, and what has not','Every part was checked by computer: against all other parts through a full turn, for forces, stresses, friction and play, with printing errors added on top. A physics model then ran 2,572 turns with random friction, speed and errors, and four complete programs, without a single fault. But a model is not a printer. <b>No part of this machine has been printed yet.</b> Print the fit test first. It takes %s and shows if your printer hits the fits.'%hm(PL[0]['time'])),
       ('How the pages work','The blue box shows the parts for the step. In the pictures, new parts have strong colours and an orange edge, parts that are already there are pale. Numbers in blue circles are the things to do, in this order. The 3D model plays the same 24 steps, and you can turn it: open <a href="https://lukacslacko.github.io/turing/" color="#1d4bd8">lukacslacko.github.io/turing</a> and choose “Build it”. It also works without internet: open web/index.html in the project folder.'),
       ('Checks','Every step ends with a yellow box. Please do these checks. A fault is easy to cure in the step where it happens and hard to find later.')]
    for h,t in a: y+=d.text(h,ML,y,CW,st(13,18,'Rubik-B'))+2; y+=d.text(t,ML,y,CW,st(10.4,15.2))+11
    y+=4; d.box(ML,y,CW,BOT-y,PG,12); d.text('Contents',ML+18,y+12,200,st(13,18,'Rubik-B')); L=[(t,p) for t,p in d.toc_list]; n=(len(L)+1)//2; cw=(CW-54)/2; lh=min(17.6,(BOT-y-54)/n)
    for i,(t,p) in enumerate(L):
        cx=ML+18+(i//n)*(cw+18); cy=y+44+(i%n)*lh; d.label(t,cx,cy,8.9,'Rubik-R' if t[0].isdigit() else 'Rubik-M'); d.label(str(p),cx+cw,cy,8.9,'Rubik-M',INK,'r')
def overview(d):
    y=d.page('The machine and its sides',mark='The machine and its sides',sub='The pictures and the text always speak from your place: you stand at the crank side and look at the crank.')
    bx,f=d.image(pic('whole'),ML+62,y+6,CW-124,430,pad=6); L=[(t,)+f(u,v) for t,u,v in labs('whole')]; d.callouts(L,bx,left=ML,right=W-ML); y+=452
    T_=[('Crank side and far side','The crank side carries the gears and the crank. The far side is opposite, behind the machine as you look at it.'),('Left and right','Your left and right when you stand at the crank. The tape moves left and right.'),('Inside and outside','The inside of a side plate has the long groove for the belt. The outside is smooth.'),('Rest position','The crank arm points up. All gates are up, nothing touches the levers. Start and stop here.'),('0, blank, 1','A lever leaning to the crank is 0. Upright is blank. Leaning away from the crank is 1.'),('Rod 5 × 166','A steel rod, 5 mm thick and 166 mm long.')]
    cw=(CW-24)/2; hh=[y,y]
    for i,(a,b) in enumerate(T_): c=i%2; x=ML+c*(cw+24); hh[c]+=d.text(a,x,hh[c],cw,st(10.6,14.6,'Rubik-B'))+1; hh[c]+=d.text(b,x,hh[c],cw,st(9.8,13.8))+9
def needs(d):
    y=d.page('What you need',mark='What you need'); G={}
    for i,P in enumerate(LAY): 
        o='extra' if P['name'].startswith('Extra') else 'base'; q=G.setdefault(P['colour'],dict(base=0,extra=0,t=0)); q[o]+=PL[i]['weight']; q['t']+=PL[i]['time'] if o=='base' else 0
    y+=d.text('Filament: PLA',ML,y,CW,st(13,18,'Rubik-B'))+4; rows=[['Colour','For','Grams','Print time','Extra keys (optional)']]; use=dict(any='Fit test, any colour you like',cream='Frame, deck, levers, outer links',yellow='Bars, ties, gears, slider, star, bell keys',blue='Gates, tape, test keys, belt wheel',red='Write keys, cam disc, hook, belt plates, wedges',black='Shafts, sleeves, rollers, inner links, spring strips')
    for k in('any','cream','yellow','blue','red','black'):
        q=G[k]; sw=(lambda kk: (lambda dd,x,yy,w,h: (dd.swatch(kk,x+12,yy+h/2),dd.label(kk.capitalize() if kk!='any' else 'Any',x+23,yy+h/2+3,8.8,'Rubik-M'))))(k); rows.append([sw,use[k],'%.0f g'%q['base'],hm(q['t']),'%.0f g'%q['extra'] if q['extra'] else '–'])
    tb=sum(q['base'] for q in G.values()); te=sum(q['extra'] for q in G.values()); rows.append(['<b>Total</b>','','<b>%.0f g</b>'%tb,'<b>%s</b>'%hm(sum(q['t'] for q in G.values())),'%.0f g'%te]); y+=d.table(rows,ML,y,[74,214,62,72,93],8.8,12.2)+6
    y+=d.text('The colours are only a suggestion, but they help: blue tests, red writes, yellow carries. The gates should be printed solid, as they are on their plate, because they fall by their own weight.',ML,y,CW,st(9.4,13.4,color=GRY))+14
    cw=(CW-26)/2; y0=y
    y+=d.text('Steel',ML,y,cw,st(13,18,'Rubik-B'))+3
    for t in('<b>Three straight round rods, 1 m each:</b> 4 mm, 5 mm and 8 mm. Plain steel is fine, stainless looks nice. The next page shows how to cut them.','<b>19 balls of 3 mm</b> and <b>1 ball of 5 mm</b>. Keep a few spare ones, they roll away.'): y+=d.text(t,ML,y,cw,st(10,14.4))+6
    d.rod(4,1000,ML,y+10,cw,.24); d.rod(5,1000,ML,y+24,cw,.24); d.rod(8,1000,ML,y+40,cw,.24); [d.ball(ML+8+i*13,y+62,3.6) for i in range(10)]; d.ball(ML+8+10*13+6,y+62,6)
    y1=y0; x=ML+cw+26; y1+=d.text('Tools',x,y1,cw,st(13,18,'Rubik-B'))+3
    for t in('Hacksaw with a fine blade, or a rotary tool with a thin cutting disc','File, to break the edges of the cut ends','Calliper','Small hammer and a piece of wood to protect the print','Thin blade or knife, to clean the first layer','Superglue','A little grease. Candle wax works too.'): d.dot(x+4,y1+7,2,RED); y1+=d.text(t,x+14,y1,cw-14,st(10,14.4))+3
    y1+=8; y1+=d.check('No screws, no springs, no ball bearings. Wedges, press fits and thin printed arms do these jobs.',x,y1,cw,'note')
    y=max(y1,y+82)+14; h=BOT-y; d.box(ML,y,CW,h,PG,12); d.image(pic('program'),ML+12,y+8,200,h-16,mul=PG,pad=4); x=ML+232; yy=y+16; yy+=d.text('The finished machine',x,yy,CW-250,st(13,18,'Rubik-B'))+3
    for a,b in(('Size','30 cm wide, 30 cm deep with the crank, 28 cm high'),('Table','56 cm wide, because the tape moves out to both sides'),('Weight','about 3 kg'),('Parts','%d printed pieces of %d kinds, %d steel rods, 20 balls'%(sum(p['n'] for k,p in PC.items() if not k.startswith('fit_') and k!='test__1'),sum(1 for k in PC if not k.startswith('fit_') and k!='test__1'),sum(v for k,v in SC.items() if k[0]=='#')))): d.label(a,x,yy+9,9.6,'Rubik-B'); yy+=d.text(b,x+52,yy,CW-250-52,st(9.6,13.4))+4
RODS={8:[(216,1,'Belt drum',4),(212,2,'Drum shafts','2, 3'),(166,1,'Idler drum',4),(72.5,1,'Crank',13),(55,1,'Grip',18),(19,1,'Gate, middle pin',11),(14.5,2,'Gate, hook pin; bell hammer','10, 11')],
      5:[(207,1,'Lower gate rod',12),(198,1,'Upper gate rod',12),(166,1,'Star',3),(90,1,'Bell',10),(56.5,1,'Belt driver, axle',14),(23,1,'Hook',13),(14,1,'Slider',13),(13.5,1,'Belt driver, pin',15),(11,2,'Carriers 1 and 2','2, 3'),(95,2,'Far gate, weight',11)],
      4:[(333,1,'Tape',20),(100.5,1,'M lever, pivot',7),(86,1,'M lever, tie',7),(30,1,'Crank, cross pin',18),(18.5,2,'State levers',6),(13.5,1,'Bell',10),(95,2,'Far gate, weight',11)]}
def rods(d):
    y=d.page('Cut the steel rods',mark='Cut the steel rods',sub='One metre of each thickness is enough. The bars below are drawn to scale, in the order of cutting.'); k=CW/1000.
    for t in(8,5,4):
        d.label('%d mm rod'%t,ML,y+10,12,'Rubik-B'); y+=18; x=ML; n=0
        for l,c,u,s_ in RODS[t]:
            for _ in range(c): 
                w=l*k; col=PG if u=='Far gate, weight' else PB; d.box(x,y,w-.8,24,col,2,'#8d93a0' if u=='Far gate, weight' else BLU,.8)
                if w>15: d.label(fmt(l),x+w/2,y+15.5,8.6 if w>24 else 6.8,'Rubik-M',INK,'c')
                x+=w+k*1.0; n+=l+1.0
        d.box(x,y,max(1,ML+CW-x),24,'#ffffff',2,LINE,.8); y+=30; rows=[['Length','Pieces','Used for','Step']]+[[fmt(l)+' mm','%d'%c,u,str(s_)] for l,c,u,s_ in RODS[t]]; h2=(len(rows)-1+1)//2; cw=(CW-14)/2; a=rows[:1]+rows[1:1+h2]; b=rows[:1]+rows[1+h2:]
        ha=d.table(a,ML,y,[54,42,cw-136,40],8.4,11,pad=4); hb=d.table(b,ML+cw+14,y,[54,42,cw-136,40],8.4,11,pad=4) if len(b)>1 else 0; y+=max(ha,hb)+13
    y+=d.bullets(['Cut the long pieces first. A piece may be up to 0.5 mm too short, but not too long.','Cut the grey pieces last. They are only weights: if a little less than 95 mm is left, that is fine.','File a small bevel on every end, so that it finds its hole and does not scrape the plastic.','Roll each long piece on a flat table. A bent rod wobbles: use another part of the rod for the long pieces.'],ML,y,CW,size=9.6,lead=13.6)
    if y>BOT: print('rods overfull %.0f'%(y-BOT))
def printing(d):
    y=d.page('Print the parts',mark='Print the parts',sub='Every plate is a ready project for the P1S with the 0.4 mm nozzle. Open the 3MF file in Bambu Studio, choose your filament and print.')
    what={0:'Small pieces that show if the fits are right',1:'Side plate with the crank',2:'Side plate far from the crank',3:'Outer plate, 11 levers',4:'Deck, 7 levers',5:'24 outer links',6:'13 bars, 4 long ties, 2 posts, bow ties',7:'11 bars, slider, star, fork, bridge, 3 posts, bell keys',8:'4 gears, grip',9:'Both gates, tape, bell stand, carriers, 9 test keys',10:'Belt wheel, 35 test keys',11:'4 test keys, 4 spring washers',12:'Cam disc, crank arm, hook, belt plates, 7 write keys',13:'35 write keys, tape gear, wedges',14:'Tubes, spring strips, 19 inner links, props',15:'Sleeves, bushings, rollers, 5 inner links',16:'More test keys for other programs',17:'More write keys for other programs'}; rows=[['','File','On it','Time','Weight','Walls, infill']]
    for i,P in enumerate(LAY):
        sol='gate_power' in [q[0] for q in P['put']]; se='3, 15 %' if P['name'] in('Side plate power','Side plate far','Yellow 1') else '4, solid' if sol else '4, 25 %'; q=PL[i]; f='%02d_%s'%(i,P['name'].lower().replace(' ','_'))
        rows.append([(lambda c: (lambda dd,x,yy,w,h: dd.swatch(c,x+w/2,yy+h/2,4.6)))(P['colour']),f.replace('_','_<font size=1> </font>'),what[i],hm(q['time']),'%.0f g'%q['weight'],se])
    y+=d.table(rows,ML,y,[22,122,214,52,46,59],8.4,11,pad=3.6)+12
    y+=d.bullets(['Print plate 0 first and do the fit test on the next page. Change the settings, if needed, before you print the rest.','The order after that is free. For fewer colour changes go from top to bottom.','No supports, no brim. Layer height 0.2 mm, textured plate. Please do not turn parts on the plate: their direction decides how strong they are.','Plate 9 is printed solid. The gates on it must be heavy.','Plates 16 and 17 are optional. The keys on the other plates are enough for the first program.','Keep the wedges, bow ties and small washers of each plate in a box. Four wedges and two bow ties are spare.'],ML,y,CW,size=9.8,lead=13.8)
    if y>BOT: print('printing overfull %.0f'%(y-BOT))
def fit(d):
    y=d.page('Fit test',mark='Fit test',sub='Plate 0. Try every pair below. If they all feel right, the machine will fit together.'); d.image(OUT+'pics/plate_00.png',ML,y,190,150,crop=False); xx=ML+206
    d.text('Cut two or three rod pieces first: an 18.5 mm piece of the 4 mm rod and any piece of the 5 mm and 8 mm rod. Break the edges.',xx,y+6,CW-206,st(10,14.4)); d.text('In the chip, the upper row of holes has three small ribs: these holes hold a rod. The lower row lets a rod turn. All holes of the machine are of these two kinds.',xx,y+56,CW-206,st(10,14.4)); y+=160
    rows=[['Try this','It should feel like this','Too tight','Too loose'],
     ['Rods 4, 5 and 8 mm in the <b>upper</b> holes','Goes in with light hammer taps and stays','Bevel the rod more, or drill once by hand','A drop of superglue in the hole'],
     ['The same rods in the <b>lower</b> holes','Falls through by itself','Turn the matching drill through by hand','Fine up to 0.4 mm of play'],
     ['Tube in bushing A','A firm push by hand, no wobble','Scrape the ribs a little','Superglue'],
     ['Tube in sleeve 6.8','Slides on easily','Scrape the corners of the tube','Harmless'],
     ['Bushing A in the big hole','Turns freely, 0.2 to 0.3 mm of play','Clean the edge of the first layer','Fine up to 0.5 mm'],
     ['Tie in the square hole, then the wedge','Tie: by hand. Wedge: firm after a light tap','File the tie','Push the wedge in further'],
     ['Strip, ball, lever and 4 mm rod in the test cell','The lever clicks into three positions and stays there when you shake the cell','Bend the tongue of the strip down a little','Bend the tongue up a little'],
     ['Test key and write key on the piece of bar','Slides in by thumb, clicks at the end, does not fall out','File the slanted edges','A drop of superglue; the keys then stay for good'],
     ['Black link in two cream links','The pins turn freely in the holes','Run a small round file through the holes','Fine up to 0.5 mm'],
     ['Write key 1 pressed over the lever','Pushes it to 1 from every position','Look for strings on the slope','–']]
    y+=d.table(rows,ML,y,[138,150,118,109],8.5,11.4)+10
    y+=d.check('Is almost everything too tight? Then change two settings in Bambu Studio under Quality, Precision: <b>X-Y hole compensation</b> to 0.05 mm and <b>X-Y contour compensation</b> to –0.05 mm, and print plate 0 again. Is almost everything too loose, use the opposite signs. The design accepts outlines that are up to 0.1 mm off in either direction.',ML,y,CW,'note',size=9.6,lead=13.6)
    if y>BOT: print('fit overfull %.0f'%(y-BOT))
def plates_(d):
    from collections import Counter
    idx=list(range(1,len(LAY))); per=6
    for a in range(0,len(idx),per):
        y0=d.page('The plates' if a==0 else 'The plates, continued',mark='The plates' if a==0 else 'plates%d'%a,sub='So that you know what you have in your hand when a plate is done.' if a==0 else None); cw=(CW-22)/2; rh=(BOT-y0)/3.
        for j,i in enumerate(idx[a:a+per]):
            P=LAY[i]; x=ML+(j%2)*(cw+22); y=y0+(j//2)*rh; d.box(x,y,cw,rh-10,'#ffffff',9,LINE,.9); d.badge(str(i),x+16,y+16,10,BLU); d.label({'Side plate power':'Side plate, crank side','Side plate far':'Side plate, far side'}.get(P['name'],P['name']),x+32,y+20,11,'Rubik-B'); d.label('%s · %.0f g'%(hm(PL[i]['time']),PL[i]['weight']),x+cw-10,y+20,8.4,'Rubik-R',GRY,'r')
            C=Counter(q[0] for q in P['put']); t=', '.join('%s%s'%('%d&nbsp;×&nbsp;'%n if n>1 else '',NAME[k].replace(' ','&nbsp;')) for k,n in sorted(C.items(),key=lambda q:-PC[q[0]]['n'] if False else list(NAME).index(q[0]))); s_=st(7.4,9.7); h=d.height(t,cw-20,s_)
            if h>50: s_=st(6.6,8.6); h=d.height(t,cw-20,s_)
            d.image(OUT+'pics/plate_%02d.png'%i,x+10,y+30,cw-20,rh-10-36-h-8,crop=False); d.text(t,x+10,y+rh-10-h-7,cw-20,s_)
def finder(d):
    order=['cream','yellow','blue','red','black']; items=[(c,k) for c in order for k in NAME if k in PC and PC[k]['colour']==c and k!='test__1']; col=7; cw=CW/col; rh=71.; i=0; n=0; y=0; x=0
    y=d.page('Part finder',mark='Part finder',sub='Every printed part with its number of pieces and its plate.'); last=None; c=0
    for cc,k in items:
        if cc!=last:
            if last is not None: y+=rh if c else 0
            if y+rh+18>BOT: y=d.page('Part finder, continued',mark='finder2')
            d.swatch(cc,ML+6,y+6,5); d.label(cc.capitalize(),ML+16,y+10,10.5,'Rubik-B'); y+=17; c=0; last=cc
        if c==col: c=0; y+=rh
        if y+rh>BOT+4: y=d.page('Part finder, continued',mark='finder2'); c=0
        x=ML+c*cw; d.image(OUT+'thumbs/%s.png'%k,x+6,y,cw-12,36,pad=2,dpi=260); p=PC[k]; pl_=[q for q in p['plates'] if q!='0' and int(q)<16]; d.text('<b>%d×</b> %s<br/><font color="%s">plate %s</font>'%(p['n'],NAME[k],GRY,', '.join(pl_)),x+1,y+37,cw-2,st(6.9,8.3,align=1)); c+=1
def habits(d):
    y=d.page('Before you start to build',mark='Before you start to build'); T_=[('Clean the edges','The first layer often leaves a thin lip. Draw a blade along the edges of the gates, the slider, the long grooves in the side plates, the keys and the links. Sliding parts must feel smooth.'),
     ('Pressing rods in','Press fits have three small ribs in the hole. Hold the part on the wood, start the rod straight, then tap. If a rod goes in without resistance, put a drop of superglue into the hole. Some parts are held by such a fit alone, so use glue wherever a rod feels easy.'),
     ('Shafts have a groove','Every black tube has one flat side with a groove, every hole has a rib that fits into it. So gears, drums and discs can sit on a shaft in one position only.'),
     ('Letters and dots look at you','On gears, bushings and the belt wheel, the side with the letter looks outwards, to the crank. The dots of the small gears look outwards on both sides of the machine.'),
     ('Levers have a flat side','All 19 levers stand the same way: flat side to the right, the thick nose at the tip to the left.'),
     ('Wedges','Put a wedge in with the thin end first and tap it lightly. To take the machine apart, tap on the thin end.'),
     ('Dry first','Build everything dry and try it. If you like, put a trace of grease or wax on the round discs of the belt driver, on the two drums with pins and in the groove of the red cam disc. It runs without, only a little harder.')]
    pw=150; d.image(OUT+'thumbs/lever.png',W-ML-pw,y+4,pw,104,pad=4,dpi=300); d.label('flat side',W-ML-26,y+118,8.6,'Rubik-M',INK,'c'); d.label('nose',W-ML-104,y+14,8.6,'Rubik-M',INK,'c')
    for i,(h,t) in enumerate(T_): w=CW-pw-24 if i<2 else CW; y+=d.text(h,ML,y,w,st(12,16.4,'Rubik-B'))+1; y+=d.text(t,ML,y,w,st(10.2,14.8))+10
    y+=4; y+=d.check('Work on a clean table with a tray for the balls. Lay out the parts of a step in the order of the blue box before you begin.',ML,y,CW,'note')
# ---------------------------------------------------------------- using it
LANES=[('B','bell'),('M','move'),('T','tape'),('S2','state 2'),('S1','state 1')]
def bar_row(d,x,y,w,rule,num,copies=1):
    """one rule drawn as the bar lies in the hand: B on the left, blue keys in front (below), red and yellow keys at the back (above)"""
    s1,s2,t,w1,w2,wt,mv,bell=rule; T_={'S1':s1,'S2':s2,'T':t,'M':'.','B':'.'}; Wr={'S1':w1,'S2':w2,'T':wt,'M':{'L':'0','R':'1','.':'.'}[mv],'B':'bell' if bell else '.'}
    bh=13; xb=x+24; bw=w-24; d.badge(str(num),x+9,y+23,8,INK); d.box(xb,y+16.5,bw,bh,YEL,3); pos=dict(B=.085,M=.29,T=.475,S2=.68,S1=.885)
    for l,_ in LANES:
        cx=xb+bw*pos[l]; d.label(l,cx,y+26.2,7.6,'Rubik-B',INK,'c')
        if Wr[l]!='.':
            v=Wr[l]; col=YEL if v=='bell' else RED; ww=27 if v in('_','bell') else 21; d.box(cx-ww/2,y+1.5,ww,13.5,col,3.5); d.label('blank' if v=='_' else v,cx,y+11.4,7.8 if len(v)>1 or v=='_' else 9.6,'Rubik-B',INK if v=='bell' else '#ffffff','c')
        if T_[l]!='.':
            v=T_[l]; z=[('blank' if q=='_' else q) for q in v]; tx=' or '.join(z); ww=max(21,pdfmetrics.stringWidth(tx,'Rubik-B',7.8)+9); d.box(cx-ww/2,y+31,ww,13.5,BLU,3.5); d.label(tx,cx,y+40.9,7.8 if len(tx)>1 else 9.6,'Rubik-B','#ffffff','c')
    return 48
def say(r):
    """the rule in words"""
    s1,s2,t,w1,w2,wt,mv,bell=r; q=lambda v: ' or '.join('blank' if c=='_' else c for c in v); a=[]
    for n,v in(('S1',s1),('S2',s2),('the tape',t)):
        if v!='.': a.append('%s is %s'%(n,q(v)))
    b=[]
    if wt!='.': b.append('write %s'%q(wt))
    c=[]
    if w1!='.': c.append('S1 to %s'%q(w1))
    if w2!='.': c.append('S2 to %s'%q(w2))
    if c: b.append('set '+' and '.join(c))
    if mv!='.': b.append('head one cell to the %s'%dict(L='left',R='right')[mv])
    if bell: b.append('ring')
    return 'If '+' and '.join(a)+': '+', '.join(b)+'.'
def tape_strip(d,x,y,cells,head,w=17.):
    for i,c in enumerate(cells):
        d.box(x+i*w,y,w-1.5,17,BLU if c!='_' else '#dfe5f7',3); 
        if c!='_': d.label(c,x+i*w+w/2-.7,y+12.6,10,'Rubik-B','#ffffff','c')
        d.label(str(i),x+i*w+w/2-.7,y+25.5,6.2,'Rubik-R',GRY,'c')
    if head is not None: cx=x+head*w+w/2-.7; d.c.saveState(); d.c.setFillColor(HX(RED)); p=d.c.beginPath(); p.moveTo(cx-4.5,H-(y-8)); p.lineTo(cx+4.5,H-(y-8)); p.lineTo(cx,H-(y-2)); p.close(); d.c.drawPath(p,stroke=0,fill=1); d.c.restoreState()
def setup(d):
    y=d.page('Run a program',mark='Run a program',sub='The machine carries the program “Add one” after the last step. This is how you start it.')
    y+=d.bullets(['Crank in the rest position, arm up.','Set the number on the tape by tipping the levers with a finger: towards the crank is 0, upright is blank, away from the crank is 1. “Add one” starts with 1 0 1 1.',
      'Move the tape until the first digit stands in line with S1 and S2: turn a quarter turn, tip the M lever, finish the turn. Away from the crank moves the tape to the left, towards the crank to the right. Do this while S1 is upright; then no rule fits and the machine writes nothing.',
      'Set the state: S1 to 0, S2 to blank.','Turn the crank to the right, about one turn per second. Do not go faster than three turns in two seconds.','When the bell rings, the program is finished. S1 is now blank, so nothing more happens. The tape shows 1 1 0 0.'],ML,y,CW,size=10.2,lead=14.8)+8
    r=pr.run(pr.P['add']); d.box(ML,y,CW,74,PG,10); d.label('Before',ML+16,y+30,10,'Rubik-B'); tape_strip(d,ML+60,y+17,list('___1011_____'),3,14.6); d.label('After',ML+272,y+30,10,'Rubik-B'); tape_strip(d,ML+308,y+17,list(r['tape'][:12]),r['head'],14.6); d.text('The red arrow is the cell between the gates. The cells are numbered from the left, 0 to 11.',ML+16,y+52,CW-32,st(8.8,12,color=GRY)); y+=86
    y+=d.text('How to read the tape',ML,y,CW,st(13,18,'Rubik-B'))+4; bx,f=d.image(pic('levers'),ML,y,250,118,pad=6); L=labs('levers')
    for (t,u,v),n in zip(L,('0','blank','1')): a,b=f(u,v); d.label(n,a,y+132,11,'Rubik-B',INK,'c')
    x=ML+274; w=CW-274; yy=y+d.text('Seen from the right end of the tape, the crank is on the left. The state levers S1 and S2 and the move lever M are read the same way. For M, towards the crank means “left” and away from the crank means “right”.',x,y,w,st(10,14.4))+8
    yy+=d.text('The head stands still and the tape moves under it. When a rule says “head to the right”, the tape moves one cell to the left.',x,yy,w,st(10,14.4)); y=max(yy,y+144)+6
    y+=d.check('The machine never writes when it is unsure. If a lever is not quite in its click, the rule simply does not fit, and it gets its next chance one lap of the belt later. So a skipped rule costs time but never makes an error.',ML,y,CW,'note')+8
    y+=d.check('Turn only in the direction of the arrow. If the crank stops hard, do not force it: turn back a little, as far as the catch lets you, and look for the reason.',ML,y,CW,'care')
    if y>BOT: print('setup overfull %.0f'%(y-BOT))
def programming(d):
    y=d.page('Write your own program',mark='Write your own program',sub='One bar holds one rule of the Turing machine. You can change the bars while the belt is in the machine.')
    d.image(pic('keys'),ML,y,CW,190,pad=6); y+=198
    y+=d.text('This bar says: %s It is rule 4 of the program “Add one”.'%say(pr.P['add']['rules'][3]).replace('If','if',1),ML,y,CW,st(10.4,15.2))+10
    rows=[['You want','Lane','Key'],['Test the state','S1, S2','Blue key with the symbol on it. No key means: any symbol fits.'],['Test the tape','T','Blue key with the symbol. There are also keys for “0 or 1” and “0 or blank”.'],['Write a symbol on the tape','T','Red key with the symbol. No key means: leave it as it is.'],['Set the next state','S1, S2','Red key with the symbol. No key means: leave it.'],['Move the head','M','Red key 0 moves the head to the left, red key 1 to the right. No key: stay.'],['Ring the bell','B','The yellow key.'],['Do nothing','','A bar without any key is skipped.']]
    y+=d.table(rows,ML,y,[140,60,CW-200],9.2,13)+12
    y+=d.bullets(['Write your machine as a table of rules: state and symbol, then new symbol, move and new state.','Give each state a pair of symbols for S1 and S2. Two levers with three symbols make nine states. Machines with up to three states need only S1.','Make one bar per rule. At most 24 rules fit on the belt.','No two rules may fit at the same time. If a state should stop the machine, make no rule for it.','Fill the belt with copies. Six copies of four rules run faster than one, because the right rule comes round sooner. One copy is enough to work.','To change a bar, turn the crank to the rest position. The bar at the loading slot can be lifted out. One turn brings the next bar.'],ML,y,CW,size=10,lead=14.4)+8
    e=pr.keys; d.known_need=1
    y+=d.check('A bar put in the wrong way round tests the wrong levers and can jam. The letter B always lies next to the crank.',ML,y,CW,'care')
    if y>BOT: print('programming overfull %.0f'%(y-BOT))
def one_program(d,k,y,rh=48.5):
    p=pr.P[k]; r=pr.run(p); R_=p['rules']; n=len(R_); cp=24//n; y+=d.text(p['name'],ML,y,CW,st(14.5,19,'Rubik-B'))+1; y+=d.text(p['text'],ML,y,CW,st(9.6,13.6))+7
    q=['blank' if c=='_' else c for c in p['state']]; tape=['_']*12
    for i,v in p['tape'].items(): tape[i]=v
    w_=14.2; d.label('Start',ML,y+20,8.8,'Rubik-B'); tape_strip(d,ML+30,y+8,tape,p['start_head'],w_); x2=ML+30+12*w_+22; d.label('End',x2,y+20,8.8,'Rubik-B'); tape_strip(d,x2+24,y+8,list(r['tape'][:12]),r['head'],w_)
    d.text('Set S1 = %s, S2 = %s<br/>%d steps, %d turns'%(q[0],q[1],r['steps'],r['turns']),x2+24+12*w_+14,y+4,CW-(x2-ML)-24-12*w_-14,st(8.2,11.4)); y+=45
    for i,ru in enumerate(R_): bar_row(d,ML,y,272,ru,i+1); hh=d.height(say(ru),CW-288,st(8.9,12.2)); d.text(say(ru),ML+288,y+23-hh/2,CW-288,st(8.9,12.2)); y+=rh
    one=one_round(p); nm=lambda kk: NAME[kk].lower().replace('test key','test').replace('write key','write'); t='Keys for one round: %s.'%', '.join('%d&nbsp;×&nbsp;%s'%(v,nm(kk).replace(' ','&nbsp;')) for kk,v in sorted(one.items(),key=lambda z:list(NAME).index(z[0])))
    return y+d.text(t,ML,y+1,CW,st(8.6,12,color=GRY))+18
def one_round(p):
    from collections import Counter
    c=Counter()
    for r in p['rules']:
        for v in r[:3]: c['test_'+v]+=v!='.'
        for v in r[3:7]: c['write_'+{'L':'0','R':'1'}.get(v,v)]+=v!='.'
        c['bell_key']+=r[7]
    return {k:v for k,v in c.items() if v and k[-1]!='.'}
def turns_with(p,c):
    """turns until the bell with c rounds of the rules on the belt"""
    o=pr.order; n=len(p['rules']); pr.order=lambda R_: [i%n if i<n*c else None for i in range(24)]
    try: r=pr.run(p); return r['bell']
    finally: pr.order=o
def program_pages(d):
    y=d.page('Four programs',mark='Four programs',sub='The rules are drawn as you build them: bar in the hand, B on the left, blue keys in front, red and yellow keys at the back. Put the bars in from rule 1 on, and repeat.')
    y=one_program(d,'add',y-3,46.5); y=one_program(d,'parity',y-3,46.5)
    if y>BOT+12: print('programs1 overfull %.0f'%(y-BOT))
    y=d.page('Four programs, continued',mark='programs2'); y=one_program(d,'beaver',y)
    y+=d.text('How often can a program stand on the belt?',ML,y+4,CW,st(12.4,17,'Rubik-B'))+7; y+=d.text('The belt has 24 bars. The more often the rules repeat, the sooner the right one comes round. One round is enough: the result is the same, it only takes more turns. Bars without keys are skipped.',ML,y,CW,st(9.8,13.8))+8
    b,e=pr.extra(); full={k:b.get(k,0)+e.get(k,0) for k in set(b)|set(e)}; rows=[['Program','Rules','Keys of plates 6 to 13','Turns','With plates 16, 17','Turns']]; nm={'add':'Add one','beaver':'Busy beaver','parity':'Even or odd','sort':'Sort: zeros first'}
    for k in('add','parity','beaver','sort'):
        p=pr.P[k]; one=one_round(p); n=len(p['rules']); c1=min([24//n]+[b.get(a,0)//c for a,c in one.items()]); c2=min([24//n]+[full.get(a,0)//c for a,c in one.items()]); f=lambda c: '%d round%s'%(c,'' if c==1 else 's'); rows.append([nm[k],str(n),f(c1),str(turns_with(p,c1)),f(c2) if c2!=c1 else '–',str(turns_with(p,c2)) if c2!=c1 else '–'])
    y+=d.table(rows,ML,y,[118,48,132,56,CW-118-48-132-56-56,56],9.2,12.8)+6
    if y>BOT+4: print('programs2 overfull %.0f'%(y-BOT))
    y=d.page('Four programs, continued',mark='programs3'); y=one_program(d,'sort',y); y+=4
    y+=d.check('In all four programs the last rule sets S1 to blank, and no rule tests S1 for blank. So S1 upright is the parking position: you can turn the crank to load the tape or to change bars, and nothing is written.',ML,y,CW,'note')
    if y>BOT+4: print('programs3 overfull %.0f'%(y-BOT))
def rule_sheet(d):
    y=d.page('Rule sheet to copy',mark='Rule sheet to copy',sub='Write one rule per line, then build one bar per line. An empty test field means: any symbol. An empty write field means: leave it.'); X=[0,34,84,134,184,234,284,334,384,434]; hd=['Bar','S1','S2','Tape','S1','S2','Tape','Head','Bell','Note']
    d.box(ML,y,CW,32,INK,6); d.box(ML+34,y+3,148,13,BLU,4); d.label('Test: blue keys',ML+108,y+12.4,8,'Rubik-B','#ffffff','c'); d.box(ML+186,y+3,196,13,RED,4); d.label('Write: red keys',ML+284,y+12.4,8,'Rubik-B','#ffffff','c')
    for i,h in enumerate(hd): x1=X[i+1] if i<9 else CW; d.label(h,ML+(X[i]+x1)/2,y+26.5,8.4,'Rubik-M','#ffffff','c')
    y+=34; rh=(BOT-y-40)/24.
    for i in range(24):
        if i%2: d.box(ML,y+i*rh,CW,rh,PG,3)
        d.label(str(i+1),ML+17,y+i*rh+rh/2+3,8.6,'Rubik-M',INK,'c')
        for j in range(1,9): d.box(ML+X[j]+4,y+i*rh+2.5,X[j+1]-X[j]-8,rh-5,'#ffffff',4,'#9db4f3' if j<4 else '#f0a894' if j<8 else '#e0c25a',.8)
        d.line(ML+X[9]+6,y+i*rh+rh-5,ML+CW-4,y+i*rh+rh-5,'#cfcabd',.6)
    y+=24*rh+8; d.text('Head: 0 = left, 1 = right. Start with S1 = ______  S2 = ______  Tape: ______________________________',ML,y,CW,st(9.4,13.4))
def one_turn(d):
    y=d.page('What happens in one turn',mark='What happens in one turn',sub='The first five pictures look along the belt from the right. The crank side is on the left.')
    T_=[('turn1','Rest','The gates hold a bar above the levers. From left to right: M, tape, S2, S1. The blue keys hang lower than the red ones.'),('turn2','Test: it fits','The gates fall. Every blue key has teeth where a lever must <b>not</b> stand. Here all levers stand in the gaps, so the bar sinks further.'),('turn3','Test: it does not fit','Lever S1 stands under a tooth. The bar stops on it after 3 to 4 mm, the hook stays out, and the slider goes down alone. Nothing is written.'),
        ('turn4','Write','If the rule fits, the hook grips after 12 mm. Now the crank pulls the bar down with force, and the red keys push the levers into their new places.'),('turn5','Lift','The gates go up again. Tape symbol, state and M lever have their new values.'),('turn6','Step','The belt wheel brings the next bar. The M lever has moved the star to one of the two drums, whose pin turns it by a quarter: the tape moves by one cell. Then the M lever goes back to the middle.')]
    cw=(CW-22)/2; rh=(BOT-y)/3.
    for i,(n,h,t) in enumerate(T_):
        x=ML+(i%2)*(cw+22); yy=y+(i//2)*rh; th=d.height(t,cw,st(9.4,13)); d.image(pic(n),x,yy,cw,rh-th-30,pad=4); d.badge(str(i+1),x+8,yy+rh-th-20,8,BLU); d.label(h,x+22,yy+rh-th-16,10.8,'Rubik-B'); d.text(t,x,yy+rh-th-9,cw,st(9.4,13))
def trouble(d):
    y=d.page('If something goes wrong',mark='If something goes wrong',sub='Start with the first line that matches. Most faults show in the step where they happen.')
    rows=[['You see','Reason','What to do'],
     ['The crank stops hard at about a quarter turn','The gates fall too slowly and are late','Turn back a little, wait a second, go on more slowly. Then do the drop test of step 12. Clean the rollers and the rods, loosen caps that rub. As a quick help, tape two coins to the far gate.'],
     ['The crank stops at another place','A drive gear sits one tooth off, or a wedge or rod end sticks out','Compare the dots (step 16). Look for touching parts while you turn slowly.'],
     ['A gate hangs behind the other one','A small gear is one tooth off','Pull the small gear off, line up both gates, push it on again (step 12).'],
     ['The rule should fit but is always skipped','Wrong blue key, a lever not in its click, or a bar the wrong way round','Compare with the drawing of the rule. Move the levers with a finger until they click.'],
     ['A rule works sometimes','You turn too fast, or the bar stops off the middle','Turn more slowly. Watch the bar between the gates: it must stand within 1.5 mm of the middle of the levers.'],
     ['A lever is pushed but does not click','Red key not pushed in fully, or a cam roller or rod sits loose','Push the key until it clicks. Glue the loose rod.'],
     ['The belt runs too far','Brake too weak, or you turn too fast','One turn per second. If needed, bend the arms of the blue spring washers apart by 1 mm.'],
     ['The belt is hard to move','Edges in the long groove, or the brake is too strong','Smooth the groove with a blade. Press the spring washers together a little.'],
     ['The tape moves only half a cell or not at all','M lever not in its click, or the star does not slide','Tip the M lever by hand and watch the star. Look for strings on its square tube.'],
     ['The M lever does not come back to the middle','The nose of the centring arm is not in the red groove','Step 7. The nose must run between the two walls of the groove.'],
     ['The bell does not ring','The steel rod is stuck or the hammer rubs','The rod must lie loose in its saddles. Clean the pivot of the hammer.'],
     ['The crank does not turn back','That is right: the catch stops it','It gives way by up to 10° only. To turn further, lift the leaf of the catch with a screwdriver.'],
     ['The tape has run off the gear','The program went beyond the 12 cells','Set S1 upright and pull the tape back in as in step 21.']]
    y+=d.table(rows,ML,y,[142,142,CW-284],8.7,12)+10
    y+=d.check('PLA gets soft at about 55 °C. Do not leave the machine in a hot car or in the sun behind glass. Do not drive it with a power drill.',ML,y,CW,'care')
    if y>BOT: print('trouble overfull %.0f'%(y-BOT))
# ---------------------------------------------------------------- numbers
def hbar(d,x,y,w,h,col,r=3.):
    """bar with a round data end, square at the baseline"""
    if w<=0: return
    r=min(r,w,h/2); c=d.c; c.saveState(); c.setFillColor(HX(col)); p=c.beginPath(); k=.5523*r; yb=H-y-h; yt=H-y; p.moveTo(x,yb); p.lineTo(x+w-r,yb); p.curveTo(x+w-r+k,yb,x+w,yb+r-k,x+w,yb+r); p.lineTo(x+w,yt-r); p.curveTo(x+w,yt-r+k,x+w-r+k,yt,x+w-r,yt); p.lineTo(x,yt); p.close(); c.drawPath(p,stroke=0,fill=1); c.restoreState()
def axis(d,x,y0,y1,w,ticks,lim,limtext,unit='%'):
    for t in ticks: xx=x+w*t/max(ticks); d.line(xx,y0,xx,y1,'#e4e1d8',.6); d.label('%g%s'%(t,unit),xx,y1+10,7.4,'Rubik-R',GRY,'c')
    xx=x+w*lim/max(ticks); d.line(xx,y0-6,xx,y1,GRY,1.2,(5,3.4)); d.label(limtext,xx,y0-10,7.8,'Rubik-M',GRY,'c')
def numbers(d):
    y=d.page('Numbers: forces and stresses',mark='Numbers: forces and stresses',sub='From the computer model. Friction was set to 0.6 wherever that is the bad case; printed PLA on steel usually has 0.35 to 0.55.')
    rows=[['Question','Result','Limit'],
     ['Hand force on the crank, worst moment','21 N (a full 2 litre bottle)','25 N is still easy'],['Push of a bar on the levers, all together','up to 31 N','60 N is still safe'],['Do the gates fall by themselves?','Yes, up to 0.70 N of friction per gate at one turn per second','0.10 to 0.15 N expected'],
     ['Can the gate tilt and lock?','Friction is 7 % of the driving force, 19 % if a roller sticks','100 % locks'],['Can the slider lock?','Friction is 51 % of the driving force, 71 % if both rollers stick','100 % locks'],
     ['Can a lever tip over by accident?','The moving tape pushes with 0.01 N, a tape tipped on its side with 0.02 N','0.69 N needed'],['Can a key fall out?','It pulls with 0.03 N when it hangs','3 to 6 N needed'],['Do wedges hold?','Yes, from a friction of 0.04 on','0.35 to 0.6 real'],['Crank turned backwards','Stops within 9.5°, holds 4.7 Nm','about 2 Nm by hand']]
    y+=d.table(rows,ML,y,[178,216,CW-394],8.9,12.4)+16
    y+=d.text('Stress in the parts that carry the load',ML,y,CW,st(12.4,17,'Rubik-B'))+1; y+=d.text('Largest stress as a share of the strength of printed PLA: 45 MPa along the layers, 25 MPa across them. The loads include a safety margin.',ML,y,CW,st(9,12.6,color=GRY))+20
    S_=[('Outer link of the belt','35 N pull',20.4,45),('Pin of an inner link','35 N, across the layers',15.6,25),('Gear tooth, one tooth alone, three times the load','1.1 Nm × 3',14.1,45),('Belt wheel, slot','35 N',14.3,45),('Star, horn','15 N',16.8,45),('Lever','key at the bottom',9.5,45),('Tooth of a belt plate','35 N',7.0,45),('Slider, nose','30 N',6.4,45),('Hook, toe','30 N',6.0,45),('Crank arm','20 N at the grip',3.7,45),('Gate, hook pin','30 N',3.3,45)]; S_.sort(key=lambda q:-q[2]/q[3]); lw=214; bw=CW-lw-58; y0=y; rh=15.4
    axis(d,ML+lw,y0,y0+rh*len(S_)+2,bw,[0,25,50,75,100],100,'strength')
    for i,(n,l,s_,m) in enumerate(S_): yy=y0+4+i*rh; d.label(n,ML+lw-7,yy+8,8.2,'Rubik-R',INK,'r'); w=bw*s_/m; hbar(d,ML+lw,yy,w,9,BLU); d.label('%.0f %%'%(100*s_/m),ML+lw+w+5,yy+7.8,8.2,'Rubik-M')
    y=y0+rh*len(S_)+24
    y+=d.text('Arms that bend again and again',ML,y,CW,st(12.4,17,'Rubik-B'))+3; rows=[['Part','Strain','Force','Limit'],['Spring strip under a lever','0.79 %','2.5 N on the ball','1.0 % repeated'],['Spring washer, pressed all the time','0.65 %','4.5 N brake','0.65 % at rest'],['Catch','0.71 %','','1.0 % repeated'],['Frame of a blue key','0.26 %','0.23 N','1.0 % repeated'],['Bell hammer','0.26 %','','1.0 % repeated']]; y+=d.table(rows,ML,y,[190,80,120,CW-390],8.9,12.2)+4
    if y>BOT: print('numbers overfull %.0f'%(y-BOT))
def numbers2(d):
    y=d.page('Numbers: play and printing errors',mark='Numbers: play and printing errors',sub='How far can parts be off before something fails? Play of every joint was measured on the final shapes, and each printed part was assumed to be 0.1 mm off its place.')
    Bu=[('Key sideways to its lever',1.20,.58,1.3),('Bar to state lever, along the belt',1.29,.67,2.5),('Bar to tape lever, along the belt',2.36,.98,2.5),('Stroke too short, crank side',1.11,.60,1.6),('Stroke too short, far side',1.57,.77,1.6),('Stroke too deep',.86,.62,1.3),('Gate depth when a rule does not fit',1.56,.83,3.9),('Belt stops off the middle',1.37,.86,2.0)]; lw=176; bw=CW-lw-96; rh=21.5
    d.box(ML,y+1,9,9,'#A9BDF5',2); d.label('all errors on the same side',ML+14,y+9,8.6); d.box(ML+142,y+1,9,9,BLU,2); d.label('usual case',ML+156,y+9,8.6); y+=34; y0=y; axis(d,ML+lw,y0,y0+rh*len(Bu)+2,bw,[0,25,50,75,100],100,'allowed'); d.label('mm: worst of allowed',W-ML,y0-25,7.8,'Rubik-M',GRY,'r')
    for i,(n,a,b,m) in enumerate(Bu): yy=y0+5+i*rh; d.label(n,ML+lw-7,yy+9,8.6,'Rubik-R',INK,'r'); hbar(d,ML+lw,yy,bw*a/m,12,'#A9BDF5'); hbar(d,ML+lw,yy+3.2,bw*b/m,5.6,BLU,2); d.label('%.2f of %.1f'%(a,m),W-ML,yy+9,8.6,'Rubik-M',INK,'r')
    y=y0+rh*len(Bu)+28; y+=d.text('The limit is the largest error that still worked in the tests. Even if all errors point to the same side, every row stays below it, and in the usual case more than half of the room is left. The most important limit is the one along the belt. If a bar stops more than 2.5 mm before the middle of a lever, a rule that fits can be skipped, or the crank stops. If it stops 2.9 mm or more behind the middle, a rule that does not fit can be carried out.',ML,y,CW,st(10,14.4))+12
    y+=d.text('Play of the joints, to either side',ML,y,CW,st(12.4,17,'Rubik-B'))+3; J=[('Bar along its length','0.40'),('Bar in the gate, up and down','0.30'),('Bar in the gate, along the belt','3.0'),('Blue key in its groove','0.12'),('Red key in its groove','0.12'),('Lever on its rod','0.18'),('Gate on its rollers','0.47'),('Cam roller in its groove','0.38'),('Gate teeth on the small gear','0.18'),('Pins of the belt in the long groove','0.40'),('Belt while the wheel is locked','0.34'),('Tape gear on the star','0.60'),('Tape teeth on the gear','0.24'),('Tape in its lane, sideways','0.35'),('Tape in its lane, up and down','0.22'),('Deck between the side plates','0.20')]
    h2=len(J)//2; cw=(CW-16)/2; a=[['Joint','mm']]+[list(q) for q in J[:h2]]; b=[['Joint','mm']]+[list(q) for q in J[h2:]]; h_=d.table(a,ML,y,[cw-46,46],8.8,11.8,pad=4); d.table(b,ML+cw+16,y,[cw-46,46],8.8,11.8,pad=4); y+=h_+14
    y+=d.check('Printing with outlines up to 0.1 mm too thick or too thin was tested on the tape drive, the belt wheel, the hook and the keys. Beyond that, the first thing to fail is the belt wheel, at about 0.14 mm too thick.',ML,y,CW,'note')
    if y>BOT: print('numbers2 overfull %.0f'%(y-BOT))
def numbers3(d):
    y=d.page('What was tested',mark='What was tested',sub='All tests ran on the final shapes.')
    rows=[['Test','Cases','Result'],['All parts against all others through full turns','270 positions, six kinds of turns','Only the contacts that should be there'],['Every key pair on every lever position, with keys and levers off their place','3,024 strokes','No wrong match, no lever left between two positions'],['Physics model of gates, hook, bar, levers, tape and star with random friction (0.2 to 0.65), speed (0.3 to 1.5 turns per second), errors and play','322 runs, 2,572 turns','No fault'],['The four programs of this guide in the physics model, until the bell','278 turns','All correct'],['Tape drive: outlines ±0.1 mm, table tilted by 10°','1,080 cases','No jam'],['Belt wheel: outlines, friction, weight of the belt','1,344 cases','No jam up to 0.1 mm'],['Bars thrown into full tilt twice in every stroke','192 runs, 1,535 turns','No fault'],['Belt feeding into the drum by hand, all tooth positions','19 cases','The drum always takes it'],['Every assembly step: does the part get to its place?','68 moves','All paths free'],['Printed lines of the slicer against the design','18 plates','99.9 % of all edges within 0.05 mm, sharp tips come out rounder']]
    y+=d.table(rows,ML,y,[262,112,CW-374],8.9,12.4)+16
    y+=d.text('What the tests cannot tell',ML,y,CW,st(12.4,17,'Rubik-B'))+3
    for t in('Warped or stringy prints, weak layers, a wet filament. The model assumes a sound print.','Wear. The parts that rub most are the pins of the belt and the groove of the cam disc. Print spare ones if you run it for long.','The exact friction of your filament. The machine is designed for up to 0.6 and was tested up to 0.65.'): d.dot(ML+4,y+7,2,RED); y+=d.text(t,ML+14,y,CW-14,st(10,14.4))+4
    y+=10; y+=d.text('Limits of this machine',ML,y,CW,st(12.4,17,'Rubik-B'))+3
    for t in('Two state levers make nine states. The belt has room for 24 rules. More states need a wider machine with more levers per bar; more rules need a longer belt.','One tape with 12 usable cells. More tape segments of the same kind can be joined with bow ties, but then the tape sticks out further on both sides.','About one turn per second. Above 1.5 turns per second the belt may stop in the wrong place.'): d.dot(ML+4,y+7,2,RED); y+=d.text(t,ML+14,y,CW-14,st(10,14.4))+4
    if y>BOT: print('numbers3 overfull %.0f'%(y-BOT))
# ================================================================ build
def check_parts():
    u={}; 
    for s in STEPS:
        for k,n in s['parts']: u[k]=u.get(k,0)+n
    spare=dict(wedge=4,bowtie=2)
    for k,v in PC.items():
        if k.startswith('fit_') or k=='test__1': continue
        w=v['n']-spare.get(k,0)
        if u.get(k,0)!=w: print('COUNT',k,'steps use',u.get(k,0),'printed',v['n'])
    for k,n in SC.items():
        if u.get(k,0)!=n: print('COUNT steel',k,'steps use',u.get(k,0),'needed',n)
def build(path,refs,toc):
    d=Doc(path,'Turing machine: assembly guide'); d.toc_refs=refs; d.toc_list=toc
    cover(d); first(d); overview(d); needs(d); rods(d); printing(d); fit(d); plates_(d); finder(d); habits(d); n0=d.n
    for i,s in enumerate(STEPS,1): render_step(d,i,s)
    setup(d); programming(d); rule_sheet(d); program_pages(d); one_turn(d); trouble(d); numbers(d); numbers2(d); numbers3(d); d.c.save(); return d
if __name__=='__main__':
    path=sys.argv[1] if len(sys.argv)>1 else ROOT+'/docs/Turing-machine-assembly-guide.pdf'; check_parts()
    class R(dict):
        def __missing__(s,k): return '00'
    d=build('/dev/null' if False else path,R(),[('x',1)]*46); refs=R({k:str(v) for k,v in d.refs.items()}); refs['programs']=str(d.refs.get('Four programs','')); toc=[]
    for m,p in d.refs.items():
        if m in('Read this first',) or m.startswith('plates') or m in('finder2','programs2','programs3'): continue
        t=m
        for i,s in enumerate(STEPS,1):
            if (s['mark'] or 'step%d'%i)==m: t='%d. %s'%(i,s['title'])
        toc.append((t,p))
    d=build(path,refs,toc); print('pages',d.n,'size %.1f MB'%(os.path.getsize(path)/1e6))
