import math

def progress_bar(current, total, t_initial, t_cur, bar_length=50):
    fraction = current / total

    arrow = int(fraction * bar_length - 1) * '-' + '>'
    padding = int(bar_length - len(arrow)) * ' '

    ending = '\n' if current == total else '\r'
    
    time_elapsed = t_cur - t_initial
    min_remaining = math.ceil((time_elapsed/fraction - time_elapsed)/60)

    print(f'PROGRESS: [{arrow}{padding}] {int(fraction*100)}% //', 'minutes remaining:', min_remaining, end=ending)
    
    return



def progress_bar_pct_only(current, total, bar_length=50):
    fraction = current / total

    arrow = int(fraction * bar_length - 1) * '-' + '>'
    padding = int(bar_length - len(arrow)) * ' '

    ending = '\n' if current == total else '\r'

    print(f'PROGRESS: [{arrow}{padding}] {int(fraction*100)}%', end=ending)