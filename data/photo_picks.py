"""Which Visible Human Female photograph sits beside each CT key slice.
Number = millimetres below the marker that the National Library of Medicine calls 1001 (its slice position).
The CT of the knee to foot is the same donor, so those follow from the CT position: photo = 1904 - z."""
PICKS = {
 'ct-brain': [1137, 1131, 1112, 1098, 1094, 1084, 1074, 1036],
 'ct-headneck': [1108, 1131, 1152, 1182, 1202, 1231, 1240, 1257, 1268, 1294],
 'ct-spine': [1178, 1222, 1274, 1372, 1590, 1658, 1742],
 'ct-thorax': [1306, 1324, 1336, 1354, 1360, 1372, 1380, 1394, 1414, 1422, 1450, 1520],
 'ct-abdomen': [1470, 1545, 1558, 1570, 1582, 1602, 1590, 1614, 1672],
 'ct-trunk': [1530, 1566, 1614, 1700, 1742, 1832, 1846],
 'ct-upper': [1256, 1278, 1342],
 'ct-hand': [1650, 1677, 1692, 1710],
 'ct-hip': [1846, 1875, 1915, 2020, 2180, 2212],
 'ct-lower': [2216, 2256, 2354, 2559, 2572, 2594, 2624],
}
