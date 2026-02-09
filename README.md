readme can also be found at top of program
'''
copilot LLM used for coding but the idea for locating circular shapes was my logic
LLM was specifically instructed not to suggest anything and to only provide code that carried out my logic
logic returns lowest average change in turning angle between consecutive vertices per polygon, 
while excluding any polygon that contains a 90‑degree turn, and keeping only those whose 
smoothness value is below 0.1.
this was because square polygons with 90 degree angles were being averaged down by the straight edges
im not in 508 but i did check it with Georgia data and confirmed my method works universally with this data type
alabama had 4
georgia had 47
every place was verified to be circular by setting the 
number in 'circleplaces' to the returned length of circular places
'''
