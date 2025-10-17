import random as rd, numpy as np
import json
import datetime
import copy
from GAindividual import GAindividual, Character
from grid import Map

class GAtoolbox():
    """Toolbox used to integrate GA methods to the code"""
    
    def __init__(self, method:str, reference:Character, goal:float, battle_number:int, gen:int, mut_prob:float, params:dict[str:float]):
        """[method] -> 'ga' or 'cga'\\
        [ref] -> reference character\\
        [goal] -> % of wins desired for output character\\
        [battle_number] -> how many times reference character will battle each character of the population\\
        [gen] -> for how many generations the code will run\\
        [mut_prob] -> % chance of mutation probability
        [params] -> a dict with parameters unique for each available method:\\
            [ga_elitism] -> % of the characters from the population that will continue to the next generation\\
            [ga_pop_size] -> number of characters in the population \\
            [cga_grid_size] -> size of the grid for cga
        """
        self.method = method
        self.ref = reference
        self.battle_number = battle_number
        self.goal = int(goal*battle_number/100) #number of desided wins out of battle_number
        self.gen = gen
        self.mut_prob = mut_prob
        self.best = []
        self.pop = []
        if self.method=="ga":
            self.pop_size = params["ga_pop_size"]
            self.pop = self.generate_initial_population(self.pop_size)
        else:
            self.gridSize = params["cga_grid_size"]
            self.currentGrid = self.populate_cga_cells()
            
    def __str__(self) -> str:
        parameters = (f"""
                      Method: {self.method}
                      Reference: {self.ref}
                      Number of battles: {self.battle_number}
                      Goal: {self.goal} wins
                      Number of generations: {self.gen}
                      Mutation probability: {self.mut_prob}
                      Number of best NPCs: {len(self.best)}""")
        if self.method=="ga":
            parameters += f"\n Population Size (GA): {self.pop_size}"
        else:
            parameters += f"\n Grid Size (cGA): {self.gridSize}"
        return parameters

    def generate_initial_population(self,numberOfIndividuals:int) -> list[GAindividual]:
        """Generates a population of individuals that have different atribute distributions."""
        population = []
        focus_min = int(self.ref.lvl/3)
        focus_max = int(self.ref.lvl)

        #PDR
        for i in range(0,int(numberOfIndividuals/4)):
            pdr = rd.randint(focus_min,focus_max)
            pre = rd.randint(0,self.ref.lvl-pdr)
            defe = rd.randint(0,self.ref.lvl-pdr-pre)
            con = self.ref.lvl-pdr-pre-defe
            population.append(GAindividual(pdr,pre,defe,con,0))

        #PRE
        for i in range(0,int(numberOfIndividuals/4)):
            pre = rd.randint(focus_min,focus_max)
            pdr = rd.randint(0,self.ref.lvl-pre)
            defe = rd.randint(0,self.ref.lvl-pdr-pre)
            con = self.ref.lvl-pdr-pre-defe
            population.append(GAindividual(pdr,pre,defe,con,0))

        #DEFE
        for i in range(0,int(numberOfIndividuals/4)):
            defe = rd.randint(focus_min,focus_max)
            pdr = rd.randint(0,self.ref.lvl-defe)
            pre = rd.randint(0,self.ref.lvl-pdr-defe)
            con = self.ref.lvl-pdr-pre-defe
            population.append(GAindividual(pdr,pre,defe,con,0))    

        #CON    
        for i in range(0,int(numberOfIndividuals/4)):
            con = rd.randint(focus_min,focus_max)
            pdr = rd.randint(0,self.ref.lvl-con)
            defe = rd.randint(0,self.ref.lvl-pdr-con)
            pre = self.ref.lvl-pdr-pre-defe
            population.append(GAindividual(pdr,pre,defe,con,0))
        return population

    def populate_cga_cells(self) -> np.ndarray:
        individuals = self.generate_initial_population(self.gridSize[0]*self.gridSize[1])
        grid = np.empty((self.gridSize[1], self.gridSize[0]), dtype=object)
        
        for y in range(self.gridSize[1]):
            for x in range(self.gridSize[0]):
                grid[y,x] = individuals.pop(rd.randint(0, len(individuals) - 1))        
        return grid
        
    def get_grid_string(self) -> str:
        lines = []
        lines.append(f"Grid {self.gridSize[0]}x{self.gridSize[1]}")
        lines.append("=" * (self.gridSize[0] * 8 + 1))
        
        for y in range(self.gridSize[1]):
            row = "|"
            for x in range(self.gridSize[0]):
                cell = self.currentGrid[y, x]
                if cell is None:
                    row += "  None |"
                else:
                    row += f" {cell.id}|"
            lines.append(row)
            lines.append("-" * (self.gridSize[0] * 8 + 1))
        
        return "\n".join(lines)
 
    def get_neighbors(self, x, y) -> tuple[int]:
        neighbors = []
        # Iterar em todas as 8 direções possíveis
        for dx in [-1, 0, 1]:
            for dy in [-1, 0, 1]:
                if dx == 0 and dy == 0:  # Pula a própria célula
                    continue
                    
                nx, ny = x + dx, y + dy
                
                # Verifica se está dentro dos limites
                if 0 <= nx < self.gridSize[0] and 0 <= ny < self.gridSize[1]:
                    neighbors.append((nx, ny))
        return neighbors 
 
    def evaluation(self, character:GAindividual) -> float:
        """character: GAindividual object; individual to be evaluated.
        Returns: individual fitness
        fit is distance from goal. 0 is best."""
        rounds, wins = self.tourney(battle_number=self.battle_number, target=character)
        #print(f"indiv:{character} ; wins: {wins}")
        fit =  abs(self.goal - wins) + abs(character.lvl - self.ref.lvl)*1.5 #lower lvl is better
        if fit < 0: fit = 0
        return fit

    def tourney (self, battle_number:int, target:GAindividual) -> list[float,int]:
        """target: GAindividual object; individual to battle against reference
        battle_number: int; number of battles reference and [target] go through.
        Returns: [rounds, wins]
            [rounds]: float; average number of rounds all battles took
            [wins]: int; number of victories [target] had"""
        wins = 0
        rounds = 0
        for _ in range(battle_number):
            battle_result, round_qty = self.ref.battle(target=target,drawWin=False, drawLimit=10)
            rounds += round_qty
            if not battle_result: #battle result is true only if caller wins. i want the wins of target!
                wins += 1
        rounds = rounds/battle_number
        return rounds, wins
    
    def crossover (self,char1:GAindividual, char2:GAindividual, gen:int) -> tuple[GAindividual, GAindividual]: 
        """char1, char2: GAindividual object; individuals to go through crossover.
        gen: int; current generation.
        Returns: tuple; children of [char1] and [char2]  
        """
        gene1 = copy.deepcopy(char1.gene) 
        gene2 = copy.deepcopy(char2.gene)

        child1_gene = []
        child2_gene = []
        cut_point = rd.randint(1,3)

        for i in range(0,4):
            if i < cut_point:
                child1_gene.append(gene1[i]) 
                child2_gene.append(gene2[i]) 
            else:
                child1_gene.append(gene2[i]) 
                child2_gene.append(gene1[i]) 

        child1 = GAindividual(pdr=child1_gene[0], pre=child1_gene[1], defe=child1_gene[2], con=child1_gene[3], born_in=gen)
        child2 = GAindividual(pdr=child2_gene[0], pre=child2_gene[1], defe=child2_gene[2], con=child2_gene[3], born_in=gen)
        child = rd.choice([child1,child2])
        return child
    
    def mutation (self,character:GAindividual) -> GAindividual:
        """character: GAindividual object; Individual to be tested if they'll go through mutation.
        Returns: Gaindividual object; Mutated individual (if suceeded in mutation probability check)"""
        char_gene = copy.deepcopy(character.gene)
        for i in range(0,4):
            if rd.random() <= self.mut_prob:
                mutation_value = rd.randint(-10,10)
                while mutation_value==0:
                    mutation_value = rd.randint(-10,10)
                char_gene[i] += mutation_value
        character.set_atributes(atribute_list=char_gene)
        return character
         
    def evolve(self):
        """Evolutionary Loop"""
        
        for g in range(0,self.gen+1):
            print(f"Generation {g}")
            
            #evaluate current population
            for indiv in self.pop:
                indiv.fix_min_atributes()
                indiv.atrib_proportion()
                indiv.fit = self.evaluation(character=indiv)
                if (indiv.fit<=10) and (indiv not in self.best): 
                    #Save a list with individuals with fit less than 10
                    self.best.append(copy.copy(indiv)) 
                    
            #selection
            self.pop = sorted(self.pop, key=lambda x: x.fit) #Sorts population according to fit value
            while len(self.pop)>self.pop_size:               #Remove individuals with the worst fit until the population number is normalized
                self.pop.remove(self.pop[-1]) 

            #Breaks loop if last gen is reached
            if (g==self.gen): break                          #Breaks loop if last gen is reached

            #newAdditions to population
            newAdditions = []

            #crossover & mutation
            """Crossover is done by randomly picking two individuals"""
            for i in range(int(self.pop_size/2)):
                #pick parents
                parent1 = rd.choice(self.pop)
                parent2 = rd.choice(self.pop)
                while parent2==parent1:
                    parent2 = rd.choice(self.pop)
                #crossover
                child = self.crossover(char1=parent1, char2=parent2, gen=g)
                #mutation
                child = self.mutation(character=child)
                #add to population
                if child not in newAdditions:
                    newAdditions.append(child)

            self.pop.extend(newAdditions)

        #output archive
        self.best = sorted(self.best, key=lambda x: x.fit)
        self.output_archive()
 
    def cGA_evolve(self):
        """Evolutionary Loop"""
        
        for g in range(0,self.gen+1):
            print(f"Generation {g}")
                      
            #evaluate current population
            for y in range(self.gridSize[1]):
                for x in range(self.gridSize[0]):
                    indiv:GAindividual = self.currentGrid[y,x]
                    indiv.fix_min_atributes()
                    indiv.atrib_proportion()
                    indiv.fit = self.evaluation(character=indiv)
                    if (indiv.fit<=10) and (indiv not in self.best): 
                        #Save a list with individuals with fit less than 10
                        self.best.append(copy.deepcopy(indiv)) 
                        
            #Breaks loop if last gen is reached
            if (g==self.gen): break                          #Breaks loop if last gen is reached
                        
            #newGrid
            newGrid = np.empty((self.gridSize[1], self.gridSize[0]), dtype=object) 
                        
            for y in range(self.gridSize[1]):
                for x in range(self.gridSize[0]):
                    neighbors = self.get_neighbors(x,y)
                    parent1, parent2 = rd.sample(neighbors, 2)
                    while parent1==parent2: parent2 = rd.choice(neighbors)
                    parent1 = self.currentGrid[parent1[1],parent1[0]]
                    parent2 = self.currentGrid[parent2[1],parent2[0]]
                    #crossover
                    child = self.crossover(char1=parent1, char2=parent2, gen=g)
                    #mutation
                    child = self.mutation(character=child)
                    #select and add to new population
                    child.fit = self.evaluation(character=child)
                    if child.fit < self.currentGrid[y,x].fit:
                        newGrid[y,x] = child
                    else:
                        newGrid[y,x] = self.currentGrid[y,x]

            self.currentGrid = newGrid
            print(self.get_grid_string())

        #output archive
        self.best = sorted(self.best, key=lambda x: x.fit)
        
        for y in range(self.gridSize[1]):
            for x in range(self.gridSize[0]):
                self.pop.append(self.currentGrid[y,x])
        self.output_archive()

    def output_archive(self,gen=""):
        current_datetime = datetime.datetime.now()
        date_time_string = current_datetime.strftime(f"{gen}___%Y-%m-%d_%H-%M-%S")

        filename = f"experiment_{date_time_string}.txt"

        with open(filename, 'w') as file:
            file.write(f"GENERATION {gen}\n")            

            file.write(str(self))
            file.write("\nBest characters\n\n")
            for character in self.best:
                file.write(str(character))
                file.write("\n")

            file.write("\nLast population\n\n")
            for character in self.pop:
                file.write(str(character))
                file.write("\n")

def start():
    with open("input.json", "r") as f:
        data = json.load(f)
      
    ref = GAindividual(data["reference"][0],
                       data["reference"][1],
                       data["reference"][2],
                       data["reference"][3],
                       0)

    if data["method"] not in["cga","ga"]:
        raise ValueError("Methods available are: 'cga' or 'ga'. Please type one of them in 'input.json'")
    else:
        params = {
            "ga_pop_size":data["ga_pop_size"],
            "cga_grid_size":data["cga_grid_size"]
        }
        
    GA = GAtoolbox(reference    =ref, 
                   params       =params,
                   goal         =data["goal"], 
                   battle_number=data["battle_number"],
                   gen          =data["gen"],
                   method       =data["method"],
                   mut_prob     =data["mut_prob"]
                   )
    if GA.method=="ga":
        GA.evolve()
    else:
        GA.cGA_evolve()

if __name__ == "__main__":
    start()
        
