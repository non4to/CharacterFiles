import numpy as np

class Map():
    def __init__(self, x_size:int, y_size:int) -> None:
        self.x_size = x_size
        self.y_size = y_size
        self.grid = np.empty((y_size, x_size), dtype=object)
        
    def __str__(self):
        """Prints grid"""
        lines = []
        lines.append(f"Grid {self.x_size}x{self.y_size}")
        lines.append("=" * (self.x_size * 8 + 1))
        
        for y in range(self.y_size):
            row = "|"
            for x in range(self.x_size):
                cell = self.grid[y, x]
                if cell is None:
                    row += "  None |"
                else:
                    # Se for GAindividual, mostra o fitness
                    if hasattr(cell, 'fit'):
                        row += f" {cell.fit:5.1f}|"
                    else:
                        row += f" {str(cell)[:5]:>5}|"
            lines.append(row)
            lines.append("-" * (self.x_size * 8 + 1))
        
        return "\n".join(lines)
        
    def get_neighbors(self, x, y):
        neighbors = []
        # Iterar em todas as 8 direções possíveis
        for dx in [-1, 0, 1]:
            for dy in [-1, 0, 1]:
                if dx == 0 and dy == 0:  # Pula a própria célula
                    continue
                    
                nx, ny = x + dx, y + dy
                
                # Verifica se está dentro dos limites
                if 0 <= nx < self.x_size and 0 <= ny < self.y_size:
                    neighbors.append((nx, ny))
        return neighbors
    
if __name__ == "__main__":
    G = Map(10,10)
    print(G.grid[0][1])
