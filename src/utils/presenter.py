from psychopy import visual

def show_text(text: str, win: visual.Window):
    text_stim = visual.TextStim(win, text, color=[1, 1, 1], pos=(0, 0), height=1.0)
    text_stim.draw()
    win.flip()

def show_stim(stim: visual.ImageStim, fixation: visual.TextStim, win: visual.Window):
    stim.draw()
    fixation.draw()
    win.flip()

def show_fixation(fixation: visual.TextStim, win: visual.Window):
    fixation.draw()
    win.flip()