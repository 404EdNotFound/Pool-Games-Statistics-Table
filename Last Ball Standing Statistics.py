#Modules are imported here
from tkinter import *
from tkinter import colorchooser, ttk, messagebox, filedialog #Expllicit modules and sub modules are imported here
import csv, sqlite3

pool_games = [] #Temporary 2D array used to store the particular contents of the array
columns = ("Game Type", "Winner", "First one Eliminated", "Item Used", "Dark Mode", "Cue Falls")
filepath = "poolStats.csv" #Default file where all data written to the file is stored through

#Temporary file to store all details which empties out during each use
def emptyFile():
    pool_games.clear()
    with open("poolStats.csv", "w") as file:
        file.write("")

def chooseColour(type):
    colour = colorchooser.askcolor() #Allows the user to choose their own respective colour for foreground and background with colorchooser

    #Changes the whole label, background and frame based on foreground and background colour
    if type == "foreground":
        heading.config(foreground = colour[1].upper())
        gameType.config(foreground = colour[1].upper())
        winner.config(foreground = colour[1].upper())
        firstEliminated.config(foreground = colour[1].upper())
        itemUsed.config(foreground = colour[1].upper())
        darkMode.config(foreground = colour[1].upper())
        cue_ball_fouls.config(foreground = colour[1].upper())
    
    elif type == "background":
        main_page_window.config(background = colour[1].upper())
        headingFrame.config(background = colour[1].upper())
        mainFrame.config(background = colour[1].upper())
        buttonFrame.config(background = colour[1].upper())
        heading.config(background = colour[1].upper())
        gameType.config(background = colour[1].upper())
        winner.config(background = colour[1].upper())
        firstEliminated.config(background = colour[1].upper())
        itemUsed.config(background = colour[1].upper())
        darkMode.config(background = colour[1].upper())
        cue_ball_fouls.config(background = colour[1].upper())

#Used as a function to sort the data within the table
def sortFunction(tree, column, descending):
    data = [(tree.set(item, column), item) for item in tree.get_children("")]
    
    #Needed help with this part as the data contains mixed data types despite inplementing strings
    if all(value.isdigit() for value, _ in data):
        data = [(int(value), item) for value, item in data] #Sorts out any integer value
        
    data.sort(reverse=descending)
    for index, (val, item) in enumerate(data):
        tree.move(item, '', index)

#Used to sort out the data from its respective column
def on_sort(column, table):
    sort_column = table.heading(column)["text"]
    if "↑" in sort_column:
        sortFunction(table, column, False)
        table.heading(column, text=(column + " ↓"))
    else:
        sortFunction(table, column, True)
        table.heading(column, text=(column + " ↑"))

#Selects a particular entry into the system and fills the input sections
def selection():
    type_input.delete(0, END), winnerEntry.delete(0, END), first_eliminated_entry.delete(0, END), item_input.delete(0, END), dark_input.delete(0, END), cue_values.delete(0, END)
    selected = table.focus()
    
    values = table.item(selected, "values")
    type_input.insert(0, values[0]), winnerEntry.insert(0, values[1]), first_eliminated_entry.insert(0, values[2]), item_input.insert(0, values[3]), dark_input.insert(0, values[4]), cue_values.insert(0, values[5])

#Updates the particular input wherever needed
def update():
    selected = table.focus()
    values = table.item(selected, text = "", values = (type_var.get(), winnerVar.get(), eliminatedVar.get(), itemVar.get(), darkVar.get(), cueVar.get()))

# Sends this submission to the textfile and uses validation and verification techniques to ensure fields are validated properly
def submission():
    if type_var.get() == "" or winnerVar.get() == "" or eliminatedVar.get() == "" or itemVar.get() == "" or darkVar.get() == "":
        messagebox.showerror("Error!", "Please fill all fields in")
        return
    
    if not cueVar.get().isdigit:
        messagebox.showerror("Error!", "Cue Number must be integer")
        return
    
    elif winnerVar.get() == eliminatedVar.get():
        messagebox.showerror("Error!", "Winner and Eliminated Ball cannot have the same number!")
        return
    
    else:
        table.delete(*table.get_children())
        
        #Writes the file
        with open(filepath, "a") as file:
            file.write(type_var.get() + "," + winnerVar.get() + "," + eliminatedVar.get() + "," + itemVar.get() + "," + darkVar.get() + "," + str(cueVar.get()))
            file.write("\n")
        
        #Reads the file and stores all attributes as a list
        with open(filepath, "r") as file:
            count = 0
            reader = csv.reader(file)
            pool_games = list(reader)
            
            for item in pool_games:
                table.insert(parent = "", index = "end", iid = count, text = "", values = item)
                count += 1

            for column in columns:
                table.heading(column, text = column, command = lambda c=column: on_sort(c, table))

#Searches for any particular type of game when the user wants to view any particular data
def searching():
    global filepath, pool_games
    count = 0
    connector = sqlite3.connect("poolStats.db") #Connects to a database
    cursor = connector.cursor() #Creates a cursor to execute SQL algorithms
    
    #Only used for the initial stage when creating the table (comment it out when the db file is created)
    # cursor.execute("""CREATE TABLE stats (
    #                 gameType text,
    #                 winner text,
    #                 firstEliminated text,
    #                 item text,
    #                 darkMode text,
    #                 cueFouls text
    # )""")
    
    # connector.commit()
    
    cursor.execute("DELETE from stats")
    connector.commit()
    
    #Exception Handling used for opening the file
    try:
        with open(filepath, "r", newline = "") as file:
            reader = csv.reader(file)
            pool_games = list(reader)
    
    except FileNotFoundError:
        messagebox.showerror("Error!", "File cannot be found")
        
    else:
        for item in pool_games:
            cursor.execute("INSERT INTO stats VALUES (?, ?, ?, ?, ?, ?)", (item[0], item[1], item[2], item[3], item[4], item[5]))
        
        if type_var.get() != "":
            cursor.execute("SELECT * FROM stats WHERE gameType=?", (type_var.get(),))
            items = cursor.fetchall()
            table.delete(*table.get_children())
            
            for item in items:
                table.insert(parent = "", index = "end", iid = count, text = "", values = item)
                count += 1
        
        connector.commit()
        connector.close()

#Uses filedialog to communcate with the directory to save and locate files (more accessible to the user)
def saveFile():
    global filepath
    filepath = filedialog.asksaveasfilename(defaultextension=".csv", filetypes=[("CSV Files", "*.csv"), ("All Files", "*.*")])
    
    if not filepath:
        return
    
    else:
        with open(filepath, "w", newline = "") as file:
            writer = csv.writer(file)
            
            for item in table.get_children():
                value = table.item(item, "values")
                writer.writerow(value)

#Uses filedialog to load files from a specified directory and file location
def loadFile():
    global filepath
    count = 0 #Incrementor for inserting items in the Treeview Table
    filepath = filedialog.askopenfilename(filetypes=[("CSV Files", "*.csv"), ("All Files", "*.*")])
    
    if not filepath:
        return
    
    table.delete(*table.get_children())
    
    with open(filepath, "r", newline = "") as file:
        reader = csv.reader(file)
        
        #Needed help with this
        for item in reader:
            item = [element.strip() for element in item] #Checks for any unwanted whitespace
            
            if any(item):
                table.insert("", END, values = item)
                count += 1

def clear():
    table.delete(*table.get_children()) #Deletes the whole table

#Resets the screen
def refresh(current, main):
    current.destroy()
    emptyFile()
    main()

#Main page for the user
def mainWindow():
    global main_page_window, headingFrame, mainFrame, heading, buttonFrame, gameType, winner, firstEliminated, darkMode, itemUsed, cue_ball_fouls, table, type_var, winnerVar, eliminatedVar, itemVar, darkVar, cueVar, type_input, winnerEntry, first_eliminated_entry, dark_input, item_input, cue_values
    main_page_window = Tk()
    main_page_window.title("Main Page - Last Ball Standing Stats")
    
    headingFrame = Frame(main_page_window)
    heading = Label(headingFrame, text  = "Last Ball Standing Statistics", font = ("Arial", 40, "bold", "underline"))
    
    mainFrame = Frame(main_page_window)
    gameType = Label(mainFrame, text = "Game Type: ", font = ("Arial", 10, "bold"))
    type_var = StringVar()
    types = OptionMenu(mainFrame, type_var, "Last Ball Standing", "Solids vs Stripes", "Odd vs Even", "Team Battle")
    type_input = Entry(mainFrame, textvariable = type_var)
    
    winner = Label(mainFrame, text = "Ball Winner: ", font = ("Arial", 10, "bold"))
    winnerVar = StringVar()
    winnerEntry = Entry(mainFrame, textvariable = winnerVar)
    
    firstEliminated = Label(mainFrame, text = "Ball that got out first: ", font = ("Arial", 10, "bold"))
    eliminatedVar = StringVar()
    first_eliminated_entry = Entry(mainFrame, textvariable = eliminatedVar)
    
    itemUsed = Label(mainFrame, text = "Pool Stick or by Hand: ", font = ("Arial", 10, "bold"))
    itemVar = StringVar()
    itemChoice = OptionMenu(mainFrame, itemVar, "Pool / Cue Stick", "Hand")
    item_input = Entry(mainFrame, textvariable = itemVar)
    
    darkMode = Label(mainFrame, text = "Dark Mode: ", font = ("Arial", 10, "bold"))
    darkVar = StringVar()
    dark_choice = OptionMenu(mainFrame, darkVar, "Yes", "No")
    dark_input = Entry(mainFrame, textvariable = darkVar)
    
    cue_ball_fouls = Label(mainFrame, text = "Number of times Cue Ball fell in: ", font = ("Arial", 10, "bold"))
    cueVar = StringVar()
    cue_values = Entry(mainFrame, textvariable = cueVar)
    
    subimtButton = Button(mainFrame, text = "Submit Details", command = submission)
    searchButton = Button(mainFrame, text = "Search", command = searching)
    
    buttonFrame = Frame(main_page_window)
    foregroundButton = Button(buttonFrame, text = "Choose Foreground", command = lambda: chooseColour("foreground"))
    backgroundButton = Button(buttonFrame, text = "Choose Background", command = lambda: chooseColour("background"))
    ruleButton = Button(buttonFrame, text = "View Rule Screen", command = lambda: transferScreen(main_page_window, rules))
    gameButton = Button(buttonFrame, text = "View Game Mode Screen", command = lambda: transferScreen(main_page_window, gameMode))
    saveButton = Button(buttonFrame, text = "Save File", command = saveFile)
    loadButton = Button(buttonFrame, text = "Load File", command = loadFile)
    clearButton = Button(buttonFrame, text = "Clear", command = clear)
    refreshButton = Button(buttonFrame, text = "Refresh Page", command = lambda: refresh(main_page_window, mainWindow))
    selectButton = Button(buttonFrame, text = "Select", command = selection)
    updateButton = Button(buttonFrame, text = "Update", command = update)
    
    table = ttk.Treeview(main_page_window)
    table["columns"] = ("Game Type", "Winner", "First one Eliminated", "Item Used", "Dark Mode", "Cue Falls")
    
    table.column("#0", width = 0, stretch = NO)
    table.column("Game Type", width = 100, minwidth = 25, anchor = W)
    table.column("Winner", width = 100, minwidth = 25, anchor = W)
    table.column("First one Eliminated", width = 200, minwidth = 25, anchor = W)
    table.column("Item Used", width = 100, minwidth = 25, anchor = W)
    table.column("Dark Mode", width = 100, minwidth = 25, anchor = W)
    table.column("Cue Falls", width = 100, minwidth = 25, anchor = W)

    table.heading("Game Type", text = "Game Type")
    table.heading("Winner", text = "Winner")
    table.heading("First one Eliminated", text = "First one Eliminated")
    table.heading("Item Used", text = "Item Used")
    table.heading("Dark Mode", text = "Dark Mode")
    table.heading("Cue Falls", text = "Cue Falls")
            
    for column in columns:
        table.heading(column, text = column, command = lambda c=column: on_sort(c, table))

    headingFrame.grid(row = 0, column = 0, padx = 5, pady = 5)
    heading.grid(row = 0, column = 1)
    
    mainFrame.grid(row = 1, column = 0)
    gameType.grid(row = 2, column = 0, padx = 5, pady = 5)
    types.grid(row = 3, column = 0, padx = 5, pady = 5)
    
    winner.grid(row = 2, column = 1, padx = 5, pady = 5)
    winnerEntry.grid(row = 3, column = 1, padx = 5, pady = 5)
    
    firstEliminated.grid(row = 2, column = 2, padx = 5, pady = 5)
    first_eliminated_entry.grid(row = 3, column = 2, padx = 5, pady = 5)
    
    itemUsed.grid(row = 2, column = 3, padx = 5, pady = 5)
    itemChoice.grid(row = 3, column = 3, padx = 5, pady = 5)
    
    darkMode.grid(row = 2, column = 4, padx = 5, pady = 5)
    dark_choice.grid(row = 3, column = 4, padx = 5, pady = 5)
    
    cue_ball_fouls.grid(row = 2, column = 5, padx = 5, pady = 5)
    cue_values.grid(row = 3, column = 5, padx = 5, pady = 5)
    
    subimtButton.grid(row = 3, column = 6, padx = 5, pady = 5)
    searchButton.grid(row = 3, column = 7, padx = 5, pady = 5)
    
    table.grid(row = 4, column = 0)
    
    buttonFrame.grid(row = 5, column = 0)
    foregroundButton.grid(row = 5, column = 0, padx = 5, pady = 5)
    backgroundButton.grid(row = 5, column = 1, padx = 5, pady = 5)
    ruleButton.grid(row = 5, column = 2, padx = 5, pady = 5)
    gameButton.grid(row = 5, column = 3, padx = 5, pady = 5)
    saveButton.grid(row = 5, column = 4, padx = 5, pady = 5)
    loadButton.grid(row = 5, column = 5, padx = 5, pady = 5)
    clearButton.grid(row = 5, column = 6, padx = 5, pady = 5)
    refreshButton.grid(row = 5, column = 7, padx = 5, pady = 5)
    selectButton.grid(row = 5, column = 8, padx = 5, pady = 5)
    updateButton.grid(row = 5, column = 9, padx = 5, pady = 5)
    
    return main_page_window

#Rule Page for all users (accessed first before the main page - very important)
def rules():
    ruleWindow = Tk()
    ruleWindow.title("Rules Page")
    
    ruleFrame = Frame(ruleWindow, background = "White")
    
    ruleLabel = Label(ruleFrame, background = "White", foreground = "Black", font = ("Arial", 10, "bold", "underline"), text = "Rules for this interface! \n please read through them carefully before proceeding on with the interface")
    
    rule_text = Label(ruleFrame, background = "White", foreground = "Black", font = ("Arial", 10, "bold"), text = "Please ensure all fields are filled before submitting all data. There will be messages indicating whether you have filled all the fields or not. \n This will be written in a temporary file which will be emptied out, there are 2 buttons to save and load the respected file that you choose to add more data in. \n Currently you cannot edit after inputting your details so please make sure that you have written the right data. \n Please include legitimate and appropriate data and should be real based on the games that you have played. \n You are able to choose the foreground and background of the main page only but not for this page. The choice is entirely up to you and will not be monitored. \n Created by Edwin Antony through the programming language of Python with assistance from the Tkinter Module and Copilot. \n Inspired by self created games played on the pool table during his time at University. \n This system is not advanced but is created for fun. It may be written with a basic interface but it fun for personal use.")
    confirmedButton = Button(ruleFrame, text = "Go to the main Screen", command = lambda: transferScreen(ruleWindow, mainWindow))
    gameButton = Button(ruleFrame, text = "View Game Mode Screen", command = lambda: transferScreen(ruleWindow, gameMode))
    
    ruleFrame.pack(), ruleLabel.pack(), rule_text.pack(), confirmedButton.pack(), gameButton.pack()
    
    return ruleWindow

def gameMode():
    gameWindow = Tk()
    gameWindow.title("Game Modes")
    
    gameFrame = Frame(gameWindow, background = "White")
    
    last_ball_standing = Label(gameFrame, background = "White", foreground = "Black", font = ("Arial", 40, "bold", "underline"), text = "Last Ball Standing")
    last_ball_standing_text = Label(gameFrame, background = "White", foreground = "Black", font = ("Arial", 10, "bold"), text = """Last Ball Standing is a game based on any last man/woman standing game. The 
    game is based on the numbered balls 1-15 to see who is the last ball standing while
    avoiding the pockets around the pool table. The first numbered ball to fall is counted and the
    number of times the cue ball falls in which goes back to the central point where it breaks.
    The numbered balls are also racked up like normal. In terms of a photo finish, this is in
    combination of hearing skills and identifying the position of where the ball falls.""")
    
    solid_vs_stripes = Label(gameFrame, background = "White", foreground = "Black", font = ("Arial", 40, "bold", "underline"), text = "Solid vs Stripes")
    solid_vs_stripes_text = Label(gameFrame, background = "White", foreground = "Black", font = ("Arial", 10, "bold"), text = """Solid vs Stripes is similar to the pool game between the Solids (1-8) and Stripes (9-15).
    The 8 ball counts as a solid in contrast to the multiplayer pool game where it is sunk last.
    All balls must avoid sinking in the pocket. If all solids or all stripes sink in the pocket first,
    the opposing team wins but the game ends when there is only 1 ball remaining which takes the win for
    the team for fun. Cue balls and first eliminations will count and the numbered balls are racked up 
    the same way. In terms of a photo finish, this is in combination of hearing skills and identifying 
    the position of where the ball falls.""")
    
    odd_vs_even = Label(gameFrame, background = "White", foreground = "Black", font = ("Arial", 40, "bold", "underline"), text = "Odd vs Even")
    odd_vs_even_text = Label(gameFrame, background = "White", foreground = "Black", font = ("Arial", 10, "bold"), text = """Odd vs Even is similar to Solid Vs Stripes but is a battle between the Odd Numbered Balls and the Even 
    Numbered Balls. The format and penalties is the same as Solid Vs Stripes with the last ball standing taking the win for
    the team for fun. In terms of a photo finish, this is in combination of hearing skills and identifying the 
    position of where the ball falls.""")
    
    team_battle = Label(gameFrame, background = "White", foreground = "Black", font = ("Arial", 40, "bold", "underline"), text = "Team Battle")
    team_battle_text = Label(gameFrame, background = "White", foreground = "Black", font = ("Arial", 10, "bold"), text = """Team Battle is based on the corresponding colours of the numbered balls which are all on the same team. 
    The only exception is that Ball Number 8 (Black) is its own separate team and has no stripe member. The team is fully eliminated when 
    the Solid and Stripes ball of the same colour are both sunk in the pocket except for Ball Number 8 (Black) 
    which gets eliminated after it sinks. The format and penalties are the same Last ball standing takes the win for the team for fun. When the numbered
    balls are racked up. The 8 ball starts in the middle for equality and fairness. In terms of a photo finish, 
    this is in combination of hearing skills and identifying the position of where the ball falls.""")
    
    ruleButton = Button(gameFrame, text = "View Rule Screen", command = lambda: transferScreen(gameWindow, rules))
    mainButton = Button(gameFrame, text = "Go to the Main Screen", command = lambda: transferScreen(gameWindow, mainWindow))
    
    gameFrame.pack(), last_ball_standing.pack(), last_ball_standing_text.pack(), solid_vs_stripes.pack(), solid_vs_stripes_text.pack(), odd_vs_even.pack(), odd_vs_even_text.pack(), team_battle.pack(), team_battle_text.pack(), ruleButton.pack(), mainButton.pack()
    return gameWindow

#Function used to transfer to a newer screen to run as a mainloop
def transferScreen(current, new):
    current.destroy()
    new()

emptyFile()
ruleWindow = rules() #runs the first windnow
ruleWindow.mainloop() #run as a main loop to trigger such particular events