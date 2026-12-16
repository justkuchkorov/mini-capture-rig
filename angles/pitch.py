from run import load_run
import math
import matplotlib.pyplot as plt
times, accel, gyro = load_run("wrist")
rolls=[]

for item in accel:
    rad_angle=math.atan2(-item[0], math.sqrt(item[1]**2+item[2]**2))
    deg_angle=math.degrees(rad_angle)
    rolls.append(deg_angle)
angle = rolls[0]
gyro_list=[rolls[0]]
filter_angle = rolls[0]
filter_list = [rolls[0]]
for i in range(1, len(times)):
    angle = angle + (gyro[i][1] * (times[i] - times[i - 1]))
    filter_angle = 0.98 * (filter_angle + (gyro[i][1] * (times[i] - times[i - 1]))) + 0.02 * rolls[i]
    gyro_list.append(angle)
    filter_list.append(filter_angle)
plt.plot(times, rolls)
plt.plot(times, gyro_list)
plt.plot(times, filter_list)
plt.show()