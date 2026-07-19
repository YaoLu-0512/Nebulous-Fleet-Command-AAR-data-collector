import math as meth
import csv
import requests
import xml.etree.ElementTree as ET
import os
import time
import numpy as np 
import scipy
import pandas as pd

#github page: https://github.com/YaoLu-0512/Nebulous-Fleet-Command-AAR-data-collector
#original script written by Yadda_Yadda
#add big prowler

def readfile(pathname_str,namelist,dlist):
    #opens the file
    tree = ET.parse(os.fsdecode(pathname_str))
    root = tree.getroot()
    if root[4].text == 'false':
        #checks LocalPlayerWon 
        LocalPlayerTeam = root[2].text
        WinningTeam = root[5].text
        if LocalPlayerTeam == WinningTeam:
            add_dataW(root,namelist,dlist,LocalPlayerTeam)
            
        else: 
            # yes, I do know draw is possile but the 'LocalPlayerWon' parameter only has true or false
            # and using other parameters such as 'WinningTeam' also doesn't work
            add_dataL(root,namelist,dlist,LocalPlayerTeam)

def add_dataW(root,namelist,dlist,localplayerteam):

    if root[6][0][0].text == localplayerteam: # if the local player is in team A, and have won
        
        membercount = 0
        for child in root[6][0][1]:# does it for team A, then repeat for team B
            current_memeber_name = root[6][0][1][membercount][2].text 
            #gets playername
            if findname(current_memeber_name,name_list) == -1: # if it's not already in namelist, it gets added
                namelist.append([current_memeber_name,0,0,1,0])
                
            else:
                namelist[findname(current_memeber_name,name_list)][3] += 1 # adds one to the wincount_withlocal
            membercount += 1
    
        membercount = 0
        for child in root[6][1][1]:# does it for team B, adds to the loss section
            current_memeber_name = root[6][1][1][membercount][2].text 
            #gets playername
            if findname(current_memeber_name,name_list)== -1:
                namelist.append([current_memeber_name,0,1,0,0])
            else:
                namelist[findname(current_memeber_name,name_list)][2] += 1
            membercount += 1

    else: # if local player is in team B, and have won

        membercount = 0
        for child in root[6][0][1]:# does it for team A, then repeat for team B
            current_memeber_name = root[6][0][1][membercount][2].text 
            #gets playername
            if findname(current_memeber_name,name_list)== -1:
                namelist.append([current_memeber_name,0,1,0,0])
            else:
                namelist[findname(current_memeber_name,name_list)][2] += 1
            membercount += 1
    
        membercount = 0
        for child in root[6][1][1]:# does it for team B, adds to the loss section
            current_memeber_name = root[6][1][1][membercount][2].text 
            #gets playername
            if findname(current_memeber_name,name_list)== -1:
                namelist.append([current_memeber_name,0,0,1,0])
            else:
                namelist[findname(current_memeber_name,name_list)][3] += 1
            membercount += 1

def add_dataL(root,namelist,dlist,localplayerteam):
    #seems like pre-campagin replays have one extra parameter called <GameStartTimestamp>, which causes issues only in loses for some reason
    global errorcount
    try:
        if root[6][0][0].text == localplayerteam: # if the local player is in team A, and have lost
            
            membercount = 0
            for child in root[6][0][1]:# does it for team A, then repeat for team B
                current_memeber_name = root[6][0][1][membercount][2].text 
                #gets playername
                if findname(current_memeber_name,name_list)== -1: # if it's not already in namelist, it gets added
                    namelist.append([current_memeber_name,0,0,0,1])
                else:
                    namelist[findname(current_memeber_name,name_list)][4] += 1 # adds one to the wincount_withlocal
                membercount += 1
        
            membercount = 0
            for child in root[6][1][1]:# does it for team B, adds to the loss section
                current_memeber_name = root[6][1][1][membercount][2].text 
                #gets playername
                if findname(current_memeber_name,name_list)== -1:
                    namelist.append([current_memeber_name,1,0,0,0])
                else:
                    namelist[findname(current_memeber_name,name_list)][1] += 1
                membercount += 1

        else: # if local player is in team B, and have lost

            membercount = 0
            for child in root[6][0][1]:# does it for team A, then repeat for team B
                current_memeber_name = root[6][0][1][membercount][2].text 
                #gets playername
                if findname(current_memeber_name,name_list)== -1:
                    namelist.append([current_memeber_name,1,0,0,0])
                else:
                    namelist[findname(current_memeber_name,name_list)][1] += 1
                membercount += 1
        
            membercount = 0
            for child in root[6][1][1]:# does it for team B, adds to the loss section
                current_memeber_name = root[6][1][1][membercount][2].text 
                #gets playername
                if findname(current_memeber_name,name_list)== -1:
                    namelist.append([current_memeber_name,0,0,0,1])
                else:
                    namelist[findname(current_memeber_name,name_list)][4] += 1
                membercount += 1
    except:
        #print('some error happended when reading', root[9].text)
        errorcount += 1
    
def findname(name,name_list):
    for i in range(len(name_list)):
        if name == name_list[i][0]:
            return i
    return(-1)

import math

def printProgressBar(iteration, total, prefix='', suffix='', decimals=1, length=100, fill='█', printEnd="\r"):
    """
    Call in a loop to create terminal progress bar
    @params:
        iteration   - Required  : current iteration (Int)
        total       - Required  : total iterations (Int)
        prefix      - Optional  : prefix string (Str)
        suffix      - Optional  : suffix string (Str)
        decimals    - Optional  : positive number of decimals in percent complete (Int)
        length      - Optional  : character length of bar (Int)
        fill        - Optional  : bar fill character (Str)
        printEnd    - Optional  : end character (e.g. "\r", "\r\n") (Str)
    """
    # 1. Determine how granular our updates need to be. 
    # We want to update if EITHER the visible bar length changes OR the decimal percentage changes.
    resolution = max(length, 100 * (10 ** decimals))
    
    # 2. Round up the current and previous progress based on our resolution
    current_progress = math.ceil(iteration * resolution / total)
    prev_progress = math.ceil((iteration - 1) * resolution / total)
    
    # 3. Only print if the rounded progress changed, or if it's the first/last tick
    if current_progress == prev_progress and iteration != 0 and iteration != total:
        return

    # Original print logic
    percent = ("{0:." + str(decimals) + "f}").format(100 * (iteration / float(total)))
    filledLength = int(length * iteration // total)
    bar = fill * filledLength + '-' * (length - filledLength)
    print(f'\r{prefix} |{bar}| {percent}% {suffix}', end=printEnd)
    
    # Print New Line on Complete
    if iteration == total: 
        print('')

def sortbyparam(d_array,paramtosort): # sorts the list of data by the parameter we want, and returns the top 5
    sorted_arr = d_array[d_array[:, paramtosort].astype(float).argsort()[::-1]]
    return (sorted_arr[np.arange(0,6)])

def get_ratio(d_array_in,numerator_index,denominator_index):# calculates the raito between 2 parameters
    # unelegant solution, but it seems like numpy can perform operations between array with str and pure numerical arrays, so this needs to be done
    d_array = d_array_in[:,1:].astype(float) # this method to fix will be repeated in the future

    num = d_array[:, numerator_index-1]
    den = d_array[:, denominator_index-1] + d_array[:, numerator_index-1]
    
    # zero divide by zero might happen , if that happens this outputs 0 instead
    safe_division = np.divide(num, den, out=np.zeros_like(num), where=(den != 0))
    
    ratio_arr = np.array([safe_division])
    return (ratio_arr.transpose())

def get_top_ratio(d_array,numerator_index,denominator_index,top_how_many): 
    #calculates the raio for 2 gieven parameters, add this ratio to the main data matrix and returns a sorted list with the top {top_how_many}
    new_d_array = np.append(d_array,get_ratio(d_array,numerator_index,denominator_index),axis = 1)
    sorted_d_arr = sortbyparam(new_d_array,(new_d_array.shape[1]-1))
    top_of_sorted = sorted_d_arr[np.arange(0,top_how_many)]
    return new_d_array, top_of_sorted

def print_data(d_array,param):#just spits out a list with names and the specified column
    data2show = d_array[:, [0, param]]
    print(data2show)


name_list = [] #organised as [playername, wincount_vslocal,losecount_vslocal,wincount_withlocal,losecount_withlocal]
d_list = []

print('Copy paste the path of your replay folder here')
directory_str = input()
directory = os.fsdecode(directory_str)
errorcount = 0

xml_files = [file for file in os.listdir(directory) if file.endswith(".xml")]
total_xml_files = len(xml_files)

bar_width = 40

if total_xml_files > 0:
    # Initial call to print 0% progress
    printProgressBar(0, total_xml_files, prefix='Progress:', suffix='Complete', length=bar_width)

    for i, file in enumerate(xml_files):
        current_file_name = os.path.join(directory, file)
        readfile(current_file_name, name_list, d_list)
        # Update Progress Bar
        printProgressBar(i + 1, total_xml_files, prefix='Progress:', suffix='Complete', length=bar_width)
else:
    print("No XML files found in the directory")

print(errorcount,'errors happened while reading, pre-campaign replays are incompatible with this version of data extractor, this is a known issue')
# this marks the end of the data extraction part, and the rest is reading and processing them

name_arr = np.array(name_list)
#print(name_arr)

#winrate against 
processed_d_arr, topwinrate = get_top_ratio(name_arr,2,1,5)
print('top 5 win rate against:')
print_data(topwinrate,topwinrate.shape[1]-1)

#loserate against 
processed_d_arr, topwinrate = get_top_ratio(name_arr,1,2,5)
print('top 5 lose rate against:')
print_data(topwinrate,topwinrate.shape[1]-1)

#winrate with
processed_d_arr, topwinrate = get_top_ratio(name_arr,3,4,5)
print('top 5 win rate with:')
print_data(topwinrate,topwinrate.shape[1]-1)

#loserate with
processed_d_arr, topwinrate = get_top_ratio(name_arr,4,3,5)
print('top 5 lose rate with:')
print_data(topwinrate,topwinrate.shape[1]-1)
