import csv
t_us_list = []
count_list = []
with open("recordings/run_2026-12-16_09-29-52.csv", "r", newline="") as f:
    reader = csv.DictReader(f)
    before = 0
    for row in reader:
        if int(row["led"])==1 and before == 0:
            t_us_list.append(row["t_us"])
            count_list.append(row["count"])
            before = 1
        elif int(row["led"])==0:
            before = 0
            continue
print(t_us_list)
print(count_list)