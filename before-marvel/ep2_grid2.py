import ep2_head; from ep2_head import P
T = '/home/claude/p44/t/'
P.gridview('eagle2/p53.jpg', (690, 50, 810, 200), 5.0, T + 'p2_h1.jpg', step=10)
P.gridview('eagle4/p51.jpg', (735, 880, 991, 1399), 2.0, T + 'p2_h2.jpg', step=25, sat=1.15)
P.gridview('eagle2/p54.jpg', (0, 470, 440, 1390), 1.0, T + 'p2_h3.jpg', step=50)
P.gridview('eagle2/p51.jpg', (15, 30, 720, 480), 1.35, T + 'p2_h4.jpg', step=50)
P.gridview('eagle3/p46.jpg', (20, 60, 2000, 760), .5, T + 'p2_h5.jpg', step=100, sat=1.15, den=3)
P.gridview('eagle4/p44.jpg', (10, 40, 991, 460), 1.0, T + 'p2_h6.jpg', step=50, sat=1.15)
