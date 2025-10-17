import typing

class Grid():
    def __init__(self,x_size:int, y_size:int) -> None:
        self.x_size:int = x_size
        self.y_size:int = y_size
        self.currentGrid:list[list[dict[str, object]]] = self.build_grid()
        self.oldGrids:list[list[list[dict[str, object]]]] = []

    def build_grid(self):
        # grid = {}
        grid: list[list[dict[str, object]]] = [
            [
                {
                } for _ in range(self.x_size)
            ] for _ in range(self.y_size)
        ]
        return grid

    def get_neighbors(self,x,y):
        neighbors = []
        if x==0 and y==0:
            neighbors=((0,1),(1,0),(1,1))
        elif x==0 and y==self.y_size-1:
            neighbors=((0,self.y_size-2),(1,self.y_size-2),(1,self.y_size-1))
        elif x==self.x_size-1 and y==0:
            neighbors=((self.x_size-2,0),(self.x_size-2,1),(self.x_size-1,1))
        elif x==self.x_size-1 and y==self.y_size-1:
            neighbors=((self.x_size-1,self.y_size-2),(self.x_size-2,self.y_size-2),(self.x_size-2,self.y_size-1))
        elif x == 0 and y != self.y_size-1:
            for ix in range(0, 2):
                for iy in range(-1, 2):
                    if not (ix == 0 and iy == 0):
                        neighbors.append((x + ix, y + iy))
        elif y == 0 and x != self.x_size-1:
            for ix in range(-1, 2):
                for iy in range(0, 2):
                    if not (ix == 0 and iy == 0):
                        neighbors.append((x + ix, y + iy))
        else:
            for ix in range(-1, 2):
                for iy in range(-1, 2):
                    if not (ix == 0 and iy == 0):
                        neighbors.append((x + ix, y + iy))
        return neighbors 
    
if __name__ == "__main__":
    G = Grid(x_size=5,y_size=5)
    print(G.currentGrid)