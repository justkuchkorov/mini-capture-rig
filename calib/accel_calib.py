from holds import load_holds
from scipy.optimize import least_squares
import math
head = load_holds("wrist")
knobs=[0, 0, 0, 16384, 16384, 16384]
def errors(knobs):
    errors_list = []
    for item in head:
        length = math.sqrt(((item[0] - knobs[0])/ knobs[3]) ** 2 + ((item[1] - knobs[1])/ knobs[4]) ** 2 + ((item[2] - knobs[2])/ knobs[5]) ** 2)
        error = length - 1
        errors_list.append(error)
    return errors_list
answers = least_squares(errors, knobs)
print(answers.x)
print(errors(answers.x))
