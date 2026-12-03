import min_heap
import random
import time
import matplotlib.pyplot as plt
import numpy as np
import csv
import math


class DirectedWeightedGraph:

    def __init__(self):
        self.adj = {}
        self.weights = {}

    def are_connected(self, node1, node2):
        for neighbour in self.adj[node1]:
            if neighbour == node2:
                return True
        return False

    def adjacent_nodes(self, node):
        return self.adj[node]

    def add_node(self, node):
        self.adj[node] = []

    def add_edge(self, node1, node2, weight):
        if node2 not in self.adj[node1]:
            self.adj[node1].append(node2)
        self.weights[(node1, node2)] = weight

    def w(self, node1, node2):
        if self.are_connected(node1, node2):
            return self.weights[(node1, node2)]

    def number_of_nodes(self):
        return len(self.adj)

# We have edited this to make it easier to understand
def dijkstra(G, source):
    pred = {} #Predecessor dictionary. Isn't returned, but here for your understanding
    dist = {} #Distance dictionary
    # create the priority queue
    Q = min_heap.MinHeap([])
    # gather all nodes
    nodes = list(G.adj.keys())

    #Initialize priority queue/heap and distances
    for node in nodes:
        # we insert all nodes into the priority queue with initial priority of infinity
        Q.insert(min_heap.Element(node, float("inf")))
        dist[node] = float("inf")
    # We decrease the key of the source node to 0 as the distance from source to itself is 0
    Q.decrease_key(source, 0)

    #Meat of the algorithm
    # we loop until the priority queue is empty
    while not Q.is_empty():
        # we extract node with lowest distance from source
        current_element = Q.extract_min()
        current_node = current_element.value
        dist[current_node] = current_element.key
        # for each neighbour of current node
        for neighbour in G.adj[current_node]:
            # check if the distance to neighbour from source is greater than current distance
            # initially all distances are infinity 
            if dist[current_node] + G.w(current_node, neighbour) < dist[neighbour]:
                # if so we decrease the key of that neighbour in the priority queue to the new distance from source to that neighbour
                Q.decrease_key(neighbour, dist[current_node] + G.w(current_node, neighbour))
                # we also update the distance to that neighbour in the distance dictionary
                dist[neighbour] = dist[current_node] + G.w(current_node, neighbour)
                pred[neighbour] = current_node
    return dist


def bellman_ford(G, source):
    pred = {} #Predecessor dictionary. Isn't returned, but here for your understanding
    dist = {} #Distance dictionary
    nodes = list(G.adj.keys())

    #Initialize distances
    for node in nodes:
        dist[node] = float("inf")
    dist[source] = 0

    #Meat of the algorithm
    for _ in range(G.number_of_nodes()):
        for node in nodes:
            for neighbour in G.adj[node]:
                if dist[neighbour] > dist[node] + G.w(node, neighbour):
                    dist[neighbour] = dist[node] + G.w(node, neighbour)
                    pred[neighbour] = node
    return dist


def total_dist(dist):
    total = 0
    for key in dist.keys():
        total += dist[key]
    return total

def create_random_complete_graph(n,upper):
    G = DirectedWeightedGraph()
    for i in range(n):
        G.add_node(i)
    for i in range(n):
        for j in range(n):
            if i != j:
                G.add_edge(i,j,random.randint(1,upper))
    return G


#Assumes G represents its nodes as integers 0,1,...,(n-1)
def mystery(G):
    n = G.number_of_nodes()
    d = init_d(G)
    for k in range(n):
        for i in range(n):
            for j in range(n):
                if d[i][j] > d[i][k] + d[k][j]: 
                    d[i][j] = d[i][k] + d[k][j]
    return d

def init_d(G):
    n = G.number_of_nodes()
    d = [[float("inf") for j in range(n)] for i in range(n)]
    for i in range(n):
        for j in range(n):
            if G.are_connected(i, j):
                d[i][j] = G.w(i, j)
        d[i][i] = 0
    return d

# -------------------------Part 1-------------------------

#--------------Dijstkra Approx Implementation-------------

# the main idea of this adding a dictionary that keeps track of how many times each node has been relaxed
# relaxing a node is when we update the distance to that node (this is when we find a shorter path to that node)
# I will use the same structure as the dijkstra function but I will implement a number_of_relaxations dictionary 

def dijkstra_approx(G, source, k):
    pred = {}   # predecessor dictionary (not returned, but useful to track paths)
    dist = {}   # distance dictionary
    Q = min_heap.MinHeap([])
    nodes = list(G.adj.keys())

    #This is the new dictionary to track how many times each node has been relaxed
    number_of_relaxations = {}

    #Initialize priority queue/heap and distances
    for node in nodes:
        Q.insert(min_heap.Element(node, float("inf")))
        dist[node] = float("inf")

        # here we initialize the number of relaxations for each node to 0
        # we havent relaxed anything yet
        number_of_relaxations[node] = 0  

    Q.decrease_key(source, 0)

    # Meat of algorithm
    while not Q.is_empty():
        current_element = Q.extract_min()
        current_node = current_element.value
        dist[current_node] = current_element.key

        # for loop for relaxing neighbours of current_node
        for neighbour in G.adj[current_node]:

            # calculate the new distances to neighbours from current node
            new_dist = dist[current_node] + G.w(current_node, neighbour)

            # here is our condition
            # we only relax a neighbour if the new distance is less than current
            # and if the number of times the node has been relaxed is less than k
            if new_dist < dist[neighbour] and number_of_relaxations[neighbour] < k:
                # we decrease key in the heap, update the distance, and update the predecessor
                Q.decrease_key(neighbour, new_dist)
                dist[neighbour] = new_dist
                pred[neighbour] = current_node

                # here we increment relaxation number of that node in the dictionary
                number_of_relaxations[neighbour] += 1

    return dist

# Random graph generation
def create_random_graph(n, m):
    """Sparse directed graph with n nodes and m random edges."""
    G = DirectedWeightedGraph()
    for i in range(n):
        G.add_node(i)
    edges = set()
    attempts = 0
    while len(edges) < m and attempts < m * 10:
        a = random.randint(0, n - 1)
        b = random.randint(0, n - 1)
        if a != b and (a, b) not in edges:
            edges.add((a, b))
            G.add_edge(a, b, random.randint(1, 20))
        attempts += 1
    return G

#----------------------Bellman-Ford Approx Implementation----------------

# we have explained what relaxing a node is above
# Same type of implmentation as dijkstra approx as we will be implementing a number_of_relaxations dictionary
# We will stick to the same structure as the bellman_ford function but we will implement the number_of_relaxations dictionary

def bellman_ford_approx(G, source, k):
    pred = {}   # predecessor dictionary (not returned, but useful to track paths)
    dist = {}   # distance dictionary
    nodes = list(G.adj.keys())

    # This is the new dictionary to track how many times each node has been relaxed
    number_of_relaxations = {}

    #Initialize distances
    for node in nodes:
        dist[node] = float("inf")
        # here we set the number of relaxations for each node to 0
        number_of_relaxations[node] = 0   

    dist[source] = 0

    # Meat of algorithim

    # for V - 1 times we run through all the nodes and relax their neighbours
    for _ in range(G.number_of_nodes()):
        # for loop for going through all the nodes in the graph
        for node in nodes:
            # for loop for relaxing neighbours of current node
            for neighbour in G.adj[node]:
                # calculate the new distance to neighbour from current node
                new_dist = dist[node] + G.w(node, neighbour)

                # We implement a condition
                # first we check if the new distance is less than the current distance
                # And if the number of times the neighbour has been relaxed is less than k
                if new_dist < dist[neighbour] and number_of_relaxations[neighbour] < k:

                    # update distance and predecessor
                    dist[neighbour] = new_dist
                    pred[neighbour] = node

                    # increment the number of relaxations for that neighbour in the dictionary
                    number_of_relaxations[neighbour] += 1

    return dist

#-------------------Experiment Suite 1------------------


# in this experiment suite we will be testing the approximation algorihims we implemented above

#--------------------Experiment 1.1------------------

# in experiment 1.1 we will be testing the effect of k on the approximation accuracy of both algorithms
# graphs with 30 nodes and edges between 1 and 20 weights. 100 Trials
# we will calculate ratios and plot average ratios for each k value for both algorithms on the same plot
# therefore we can see the effect of k on the approximation accuracy of both algorithms and compare them to each other

def experiment_1_1_vary_k():

    # 30 nodes
    n = 30
    # max edge weight of 20
    upper = 20
    # 100 trials
    trials = 100
    # source node will be 0 for all our tests
    source = 0
    # we will be testing k values from 1 to n-1
    # k = n would be the same as exact algorithim
    # k = 0 would be same as doing nothing
    k_values = list(range(1, n))

    avg_dijkstra_ratios = []
    avg_bf_ratios = []
    # for each k value
    for k in k_values:
        dijkstra_ratios = []
        bf_ratios = []
        # for each trial
        for _ in range(trials):
            # crete a random graph
            G = create_random_complete_graph(n, upper)
            # calculate total distance of djikstra and bellman ford and their approximations
            exact_dijkstra = total_dist(dijkstra(G, source))
            exact_bf = total_dist(bellman_ford(G, source))

            approx_dijkstra = total_dist(dijkstra_approx(G, source, k))
            approx_bf = total_dist(bellman_ford_approx(G, source, k))
            # calculate the ratio
            dijkstra_ratios.append(approx_dijkstra / exact_dijkstra)
            bf_ratios.append(approx_bf / exact_bf)
        # calculate average ratio (this is what will be plotted)
        avg_dijkstra_ratios.append(sum(dijkstra_ratios) / len(dijkstra_ratios))
        avg_bf_ratios.append(sum(bf_ratios) / len(bf_ratios))

    plt.figure(figsize=(10, 6))
    plt.plot(k_values, avg_dijkstra_ratios, marker="o", label="Dijkstra Approx")
    plt.plot(k_values, avg_bf_ratios, marker="s", linestyle="--", label="Bellman-Ford Approx")
    # this is the line for the exact algorithim as ratio = 1
    plt.axhline(y=1.0, linestyle=":", linewidth=1, label="Exact = 1")
    # we plot k vs average ratio
    plt.xlabel("k (maximum relaxations per node)")
    plt.ylabel("Average Approximate Total Distance / Exact Total Distance")
    plt.title("Experiment 1.1: Effect of k on Approximation Accuracy")
    plt.legend()
    plt.grid(True)
    plt.tight_layout()
    plt.savefig("experiment_1_1_plot.png")
    plt.show()

#--------------------Experiment 1.2------------------

# in this experiment we will be changin the graph size (number of nodes)
# testing the effects of graph size on the approximation accuracy of both algorithms

def experiment_1_2_vary_graph_size():
    # we have premade varying node sizez
    node_sizes = [10, 20, 30, 40, 50, 60, 70, 80, 90, 100]
    upper = 20
    # 100 trials
    trials = 20
    source = 0
    # keep k at k = 3
    k = 3

    avg_dijkstra_ratios = []
    avg_bf_ratios = []
    # for each node size
    for n in node_sizes:
        dijkstra_ratios = []
        bf_ratios = []
        # for each trial
        for _ in range(trials):
            # create random graph
            G = create_random_complete_graph(n, upper)
            # calculate exact and approximationn distances of both algorithims
            exact_dijkstra = total_dist(dijkstra(G, source))
            exact_bf = total_dist(bellman_ford(G, source))

            approx_dijkstra = total_dist(dijkstra_approx(G, source, k))
            approx_bf = total_dist(bellman_ford_approx(G, source, k))
            # calculate ratios and append to list
            dijkstra_ratios.append(approx_dijkstra / exact_dijkstra)
            bf_ratios.append(approx_bf / exact_bf)
        # calculate average ratio
        avg_dijkstra_ratios.append(sum(dijkstra_ratios) / len(dijkstra_ratios))
        avg_bf_ratios.append(sum(bf_ratios) / len(bf_ratios))
    # plotting code
    plt.figure(figsize=(10, 6))
    plt.plot(node_sizes, avg_dijkstra_ratios, marker="o", label="Dijkstra Approx")
    plt.plot(node_sizes, avg_bf_ratios, marker="s", linestyle="--", label="Bellman-Ford Approx")
    plt.axhline(y=1.0, linestyle=":", linewidth=1, label="Exact = 1")

    plt.xlabel("Number of Nodes")
    plt.ylabel("Average Approximate Total Distance / Exact Total Distance")
    plt.title("Experiment 1.2: Effect of Graph Size on Approximation Accuracy")
    plt.legend()
    plt.grid(True)
    plt.tight_layout()
    plt.savefig("experiment_1_2_plot.png")
    plt.show()

#---------------------Experiment 1.3------------------

# in this experiment we will be changing graph density
# we will be testing the effects of graph density on the approximation accuracy of both algorithms
# we calculate edges using the formula m = density * (n * (n - 1))
# this way we keep the number of nodes constant and we can change the density by changing the number of edges
# we will be changing the number of edges while keeping the number of nodes constant to change the density

def experiment_1_3_vary_density():
    # set graph size at 50 nodes
    n = 50
    trials = 100
    source = 0
    # keep k at 3
    k = 3

    # density values to test
    density_values = [0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9]

    avg_dijkstra_ratios = []
    avg_bf_ratios = []

    # calculate maximum possible number of edges
    max_edges = n * (n - 1)

    # for every density value
    for density in density_values:
        # calculate number of edges based on density
        m = int(density * max_edges)

        dijkstra_ratios = []
        bf_ratios = []

        # for every trial
        for _ in range(trials):
            # create a graph
            G = create_random_graph(n, m)

            # calculate exact and approximation distances of both algorithims
            exact_dijkstra = total_dist(dijkstra(G, source))
            exact_bf = total_dist(bellman_ford(G, source))

            approx_dijkstra = total_dist(dijkstra_approx(G, source, k))
            approx_bf = total_dist(bellman_ford_approx(G, source, k))

            # here we check for edge case
            # if exact is not 0 we calculate the ratio and append to list
            # this is because if exact is 0 we would get a division by 0 error and we cant calculate the ratio
            if exact_dijkstra != 0 and exact_dijkstra != float('inf'):
                dijkstra_ratios.append(approx_dijkstra / exact_dijkstra)

            if exact_bf != 0:
                bf_ratios.append(approx_bf / exact_bf)

        # calculate average ratio and append to list for plotting
        if dijkstra_ratios:
            avg_dijkstra_ratios.append(sum(dijkstra_ratios) / len(dijkstra_ratios))
        avg_bf_ratios.append(sum(bf_ratios) / len(bf_ratios))

    # plotting code
    plt.figure(figsize=(10, 6))
    plt.plot(density_values, avg_dijkstra_ratios, marker="o", label="Dijkstra Approx")
    plt.plot(density_values, avg_bf_ratios, marker="s", linestyle="--", label="Bellman-Ford Approx")
    plt.axhline(y=1.0, linestyle=":", linewidth=1, label="Exact = 1")

    plt.xlabel("Graph Density")
    plt.ylabel("Average Approximate Total Distance / Exact Total Distance")
    plt.title("Experiment 1.3: Effect of Graph Density on Approximation Accuracy")
    plt.legend()
    plt.grid(True)
    plt.tight_layout()
    plt.savefig("experiment_1_3_plot.png")
    plt.show()

#-------------------Mystery Function Testing------------------


def build_manual_graph(edges, n):
    #Building a DirectWeightedGraph from an edge list [(u, v, w), ..]"""
    
    G = DirectedWeightedGraph()
    for i in range(n):
        G.add_node(i)
    for u, v, w in edges:
        G.add_edge(u, v, w)
    return G

def print_matrix(d, title="Distance matrix"):
    #printing matrix
    
    n = len(d)
    print(f"\n{'='*50}")
    print(title)
    print(f"{'='*50}")
    header = " " + " ".join(f"{j:>6}" for j in range(n))
    print(header)
    for i in range(n):
        row = f"{i:>3} |" + "  ".join(
            f"{'infinity':>6}" if d[i][j] == float('inf') else f"{d[i][j]:>6}"
            for j in range(n)
        )
        print(row)
    
##### EXPERIMENT-01 #####

# correctness on a simple positive-weight graph
# mystery() against Dijkstra

def experiment1_correctness():
    print("\n" + "="*60)
    print("EXPERIMENT 1 - Correctness vs Dijkstra (positive weights)")
    print("="*60)
    #6-node positive-weight graph
    
    edges = [
        (0, 1, 4), (0, 2, 2),
        (1, 2, 5), (1, 3, 10),
        (2, 3, 3), (2, 4, 8),
        (3, 4, 2), (3, 5, 1),
        (4, 5, 6),
    ]
    n = 6
    G = build_manual_graph(edges, n)
 
    mystery_d = mystery(G)
    print_matrix(mystery_d, "mystery() : all-pairs matrix")
 
    print("\nDijkstra from each source (for comparison):")
    for src in range(n):
        dist = dijkstra(G, src)
        row = [dist.get(j, float('inf')) for j in range(n)]
        print(f"  source={src}: {row}")
 
    # Verify agreement
    all_match = True
    for i in range(n):
        dist = dijkstra(G, i)
        for j in range(n):
            if mystery_d[i][j] != dist.get(j, float('inf')):
                all_match = False
                print(f"  MISMATCH at ({i},{j}): mystery={mystery_d[i][j]}, "
                      f"dijkstra={dist.get(j, float('inf'))}")
    if all_match:
        print("\n mystery() matches Dijkstra for all source-destination pairs.")
 


##### EXPERIMENT-02 #####

# negative edge weight(no negative cycles) graph
# mystery() against Dijkstra

def experiment2_negative_weights():
    print("\n" + "="*60)
    print("EXPERIMENT 2 - Negative edge weights (no negative cycle)")
    print("="*60)
 
    # Small 4-node graph with a negative edge
    edges_neg = [
        (0, 1,  5),
        (0, 2,  8),
        (1, 2, -3),   # negative edge
        (1, 3,  6),
        (2, 3,  2),
    ]
    G_neg = build_manual_graph(edges_neg, 4)
 
    d_neg = mystery(G_neg)
    print_matrix(d_neg, "mystery() with negative edge (1 -> 2 weight = -3)")
    print("""
Expected shortest paths from node 0:
  0 -> 1 = 5          (direct)
  0 -> 2 = 5 + (-3) = 2   (via node 1)
  0 -> 3 = 2 + 2    = 4   (0 -> 1 -> 2 -> 3)
""")
    print(f"  mystery reports 0 -> 1={d_neg[0][1]}, 0 -> 2={d_neg[0][2]}, 0 -> 3={d_neg[0][3]}")
 
    # Graph with a negative CYCLE – should cause values to spiral to -inf
    print("\n--- Negative cycle (0 -> 1 -> 2 -> 0 with total weight -1) ---")
    edges_cycle = [
        (0, 1,  1),
        (1, 2,  1),
        (2, 0, -3),   # negative cycle: 1+1-3 = -1
        (0, 3,  5),
    ]
    G_cycle = build_manual_graph(edges_cycle, 4)
    d_cycle = mystery(G_cycle)
    print_matrix(d_cycle, "mystery() with negative cycle")
    print("Note: values on the cycle become very negative (not -inf because")
    print("mystery() runs a fixed number of iterations), but paths")
    print("through the cycle are unreliable.")
    
    


##### EXPERIMENT-03 #####

# Empirical complexity analysis
# timing mystery() on random complete graphs of increasing size n
# results on a log-log plot to estimate polynomial degree.

   

def experiment3_complexity():
    print("\n" + "="*60)
    print("EXPERIMENT 3 - Empirical complexity (timing + log-log plot)")
    print("="*60)
 
    sizes  = [10, 20, 40, 60, 80, 100, 150, 200, 250, 300]
    trials = 3
    times  = []
 
    for n in sizes:
        run_times = []
        for _ in range(trials):
            G = create_random_complete_graph(n, upper=100)
            start = time.perf_counter()
            mystery(G)
            run_times.append(time.perf_counter() - start)
        avg = sum(run_times) / trials
        times.append(avg)
        print(f"  n={n:>4}  avg time = {avg:.6f}s")
 
    # Log-log, to estimate polynomial degree
    log_n = np.log(sizes)
    log_t = np.log(times)
    slope, intercept = np.polyfit(log_n, log_t, 1)
    print(f"\nLog-log regression slope ~= {slope:.3f}  -> O(n^{slope:.2f})")
    print("Expected slope for O(n^3): 3.0")
 
    # Plot 1: raw timing
    fig, axes = plt.subplots(1, 2, figsize=(12, 5))
 
    axes[0].plot(sizes, times, 'o-', color='steelblue', linewidth=2, markersize=6)
    axes[0].set_title("mystery() Runtime vs Graph Size", fontsize=13)
    axes[0].set_xlabel("Number of Nodes (n)", fontsize=11)
    axes[0].set_ylabel("Average Time (seconds)", fontsize=11)
    axes[0].grid(True, alpha=0.4)
 
    # Plot 2: log-log 
    fit_line = np.poly1d([slope, intercept])
    axes[1].scatter(log_n, log_t, color='steelblue', zorder=5, label="Measured")
    axes[1].plot(log_n, fit_line(log_n), 'r--', linewidth=2,
                 label=f"Fit: slope={slope:.2f}")
    axes[1].set_title("Log-Log Plot - Estimating Polynomial Degree", fontsize=13)
    axes[1].set_xlabel("log(n)", fontsize=11)
    axes[1].set_ylabel("log(time)", fontsize=11)
    axes[1].legend()
    axes[1].grid(True, alpha=0.4)
 
    plt.tight_layout()
    plt.savefig("mystery_complexity.png", dpi=150)
    plt.close()

#-------------------Part 2------------------

#-------------------A* Implementation------------------

# for this implmentation we have to find the path from source s to destination d
# we have been given a heuristic dictionary h (which gives us the estimated distance from any node to the destination d - heuristic value)
# we are using the same djisktra function as the one given
# but we are using the function f(n) = g(n) + h(n) to get the priority of each node in the heap
# where g(n) is distance from source to node
# h(n) is the heuristic value of that node
# therefore when extracting we extract the priority value f(n)
# we have to return a path from s to d
# we do this by starting at d, and then tracing back to s using the predecessor dictionary
# we then build a backwards path list and return a reversed version of that list to get the path from s to d

def a_star(G, s, d, h):
    pred = {}
    dist = {}
    # create priority queue 
    Q = min_heap.MinHeap([])
    # get list of al;l nodes
    nodes = list(G.adj.keys())

    # set initial distances to infinity and add all nodes to the priority queue 
    for node in nodes:
        Q.insert(min_heap.Element(node, float("inf")))
        dist[node] = float("inf")
    
    #distance from source to itself = 0
    dist[s] = 0

    # we get the heap priority for the source
    # we are using f(n) = g(n) + h(n)
    # since dist[s] = 0 we know f(n) = 0 + h(n)
    Q.decrease_key(s, h[s])

    #meat of the algorithm
    while not Q.is_empty():
        # get node with lowest priority (lowest f(n))
        current_element = Q.extract_min()
        current_node = current_element.value
        # if this node is the destination we break
        if current_node == d:
            break
        for neighbour in G.adj[current_node]:
            # calculate the distance from source to neighbour node
            new_dist = dist[current_node] + G.w(current_node, neighbour)

            # if our new distance is less than the current distance to that neighbour node 
            # at the start we set all nodes distances to infinity
            if new_dist < dist[neighbour]:
                # update distance to neigjbour node
                dist[neighbour] = new_dist
                # add to predecessor dictionary 
                pred[neighbour] = current_node
                # Here we are updating the priority of neighbour node
                # we are using f(n) = g(n) + h(n)
                # so we sort by the distance from source to neighbour (g(n)) + the heuristic value of neighbour (h(n))
                # therefore next time we extract min we will get the node with the lowest f(n)
                Q.decrease_key(neighbour, new_dist + h[neighbour])

    # the following is for the path reconstruction
    path =[]
    #edge case if the source is destination
    if s == d:
        path = [s]
    else:
        if d in pred:
            # set our destination to current node
            currentnode = d
            # we loop until the current node value is s
            while currentnode != s:
                # we first append current node to path
                path.append(currentnode)
                # we set current node to its predecessor
                # therefore we are moving backwards from destination
                currentnode = pred[currentnode]
            
            # we finally append source to path list
            # this is the last value as we have been moving backwards 
            path.append(s)
            # reverse our path to get path from s to d
            path.reverse()

    #as said in task sheet we return predessecor and path
    return pred, path

#------------------A* Algorithm Testing------------------

def test_a_star():

    # create a tiny graph which handmade
    G_test = DirectedWeightedGraph()

    for i in range(5):
        G_test.add_node(i)

    G_test.add_edge(0, 1, 2)
    G_test.add_edge(0, 2, 4)
    G_test.add_edge(1, 2, 1)
    G_test.add_edge(1, 3, 7)
    G_test.add_edge(2, 3, 2)
    G_test.add_edge(3, 4, 1)
    G_test.add_edge(2, 4, 5)

    source = 0
    destination = 4

    #these are the expected results for the tiny graph
    print("Expected shortest path from 0 to 4: [0, 1, 2, 3, 4]")
    print("Expected total distance to 4: 6")
    print()

    #here we run djiskra and print the distance dictionary and the distance to destination
    dijkstra_dist = dijkstra(G_test, source)
    print("Dijkstra distance dictionary:")
    print(dijkstra_dist)
    print("Dijkstra distance to destination:", dijkstra_dist[destination])
    print()


    #Here is a handmade heuristic dictionary for the tiny graph
    h_good = {
        0: 4,
        1: 3,
        2: 2,
        3: 1,
        4: 0
    }

    #Run the A* algorithm with the handmade heuristic and print the predecessor dictionary and the path returned by A*
    pred_good, path_good = a_star(G_test, source, destination, h_good)

    #print results for A* with simple heuristic
    print("A* with simple heuristic")
    print("Heuristic:", h_good)
    print("Predecessor dictionary:", pred_good)
    print("Path returned by A*:", path_good)
    print()

    #here is a h=0 heiuristic dictionary for the tiny graph

    h_zero = {
        0: 0,
        1: 0,
        2: 0,
        3: 0,
        4: 0
    }

    #run a*
    pred_zero, path_zero = a_star(G_test, source, destination, h_zero)
    #print results for A* with h = 0 heuristic and check to see if we get the same path as Dijkstra
    print("A* with h = 0")
    print("Heuristic:", h_zero)
    print("Predecessor dictionary:", pred_zero)
    print("Path returned by A*:", path_zero)
    print()

#-------------------Part 3------------------

#-------------------London Underground Graph Setup------------------

# we can start the implementation by first creating functions that read the files

# this is needed to read files


def read_london_stations(filename):
    # create a stations dictionary
    # Keys of dictionary will be station id
    # create nested dictionary for each station with the rest of the info
    stations = {}

    # open the file
    with open(filename, "r", encoding="utf-8") as file:
        # use csv reader to read the file
        reader = csv.reader(file)
        next(reader) # skip header row

        # for each row in the file 
        for row in reader:
            # we get station id and we add to dictionary
            station_id = int(row[0])
            # we add the rest of the information about the station to the dictionary as a nested dictionary on each station
            stations[station_id] = {
                "latitude": float(row[1]),
                "longitude": float(row[2]),
                "name": row[3],
                "display_name": row[4],
                "zone": row[5],
                "total_lines": int(row[6]),
                "rail": int(row[7])
            }
        return stations

# function to read london connections file

def read_london_connections(filename):

    #here we would just need a list of connections
    # we can then nest a dictionary for the connections of each station giving details
    connections = []

    # open file and use csv reader to read the file
    with open(filename, "r", encoding="utf-8") as file:
        reader = csv.reader(file)
        # skip header
        next(reader)

        # for each connection we create dictionary
        # store additional info
        for row in reader:
            connection = {
                "station1": int(row[0]),
                "station2": int(row[1]),
                "line": row[2],
                "time": int(row[3])
            }
            #for each row we add the connection to the connections list
            connections.append(connection)
    return connections

# using the reader functions we can now create a function for creating the graph from the files

def create_graph(stations, connections):

    # create a graph
    G = DirectedWeightedGraph()

    # add nodes (stations)
    for station_id in stations.keys():
        G.add_node(station_id)

    # add edges (connections) with weights (distance)
    # for each connection
    for connection in connections:
        # get the two stations that are connected
        station1 = connection["station1"]
        station2 = connection["station2"]

        # calculate the weight using time as the weight of the edge as we are trying to find the fastest path
        edge_weight = connection["time"]

        # add the edge to the graph
        # we add an edge in both directions as we create undirected graph
        G.add_edge(station1, station2, edge_weight)
        G.add_edge(station2, station1, edge_weight)

    return G

# for calculating distances for heuristic dictionary we need the following function
# this function calculates the distance between two stations using longitude and latitude values
# we use the haversine formula to calculate this
# refer to this: https://www.movable-type.co.uk/scripts/latlong.html
# haversine formula:
    # a = sin²(Δφ/2) + cos φ1 ⋅ cos φ2 ⋅ sin²(Δλ/2)
    # c = 2 ⋅ atan2( √a, √(1−a) )
    # d = R ⋅ c
    #where R is the radius of the earth (= 6371)
    # φ is latitude, λ is longitude, and Δ is the difference 
    # longitude and latitude values are in radians



def distance_stations(stations, station1, station2):

    R = 6371 # radius of the earth in km

    # get the lat and long values for the two stations
    latitude1 = stations[station1]["latitude"]
    longitude1 = stations[station1]["longitude"]
    latitude2 = stations[station2]["latitude"]
    longitude2 = stations[station2]["longitude"]

    # converting degrees to radians (we use math.radions)
    latitude1 = math.radians(latitude1)
    longitude1 = math.radians(longitude1)
    latitude2 = math.radians(latitude2)
    longitude2 = math.radians(longitude2)

    # calculating the differences Δφ and Δλ

    diff_latitude = latitude2 - latitude1
    diff_longitude = longitude2 - longitude1

    # calculating a
    a = math.sin(diff_latitude / 2) ** 2 + math.cos(latitude1) * math.cos(latitude2) * math.sin(diff_longitude / 2) ** 2
    # calculating c
    c = 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))
    # calculating distance
    d = R * c

    return d

# We need one more function to calculate the heuristic dictionary for A* algorithm
# This function will calculate the distances from each station to destination station
# This will be stored in a dictionary for easy access
# I have seperated this function from calculating distances, as the calculating distances function might be usefull later on

def calculate_heuristic(stations, destination):

    # create dictionary
    h = {}

    # for every station we calculate the distance to destination station
    # we use the helper function to calculate distance
    for station_id in stations.keys():
        h[station_id] = distance_stations(stations, station_id, destination)
    
    return h

# We have now implemented all the functions needed to create the graph and calculate the heuristic dictionary
# We can now continue with experiment suite 2 which compares Djisktra and A* algorithims on the long underground.

#-------------------Experiment Suite 2------------------


#-------------------Experiement 2.1------------------

# in this experiment we will be comparing the runtime of Dijkstra and A* algorithms for all pairs of stations in the london underground graph

# in order to make the test fair below is a modified version of Dijsktra
# this version will stop the algorithim as soon as we reach the destination instead of calculating the distance to all nodes in the graph
def dijkstra_to_destination(G, source, destination):
    pred = {}
    dist = {}
    Q = min_heap.MinHeap([])
    nodes = list(G.adj.keys())

    for node in nodes:
        Q.insert(min_heap.Element(node, float("inf")))
        dist[node] = float("inf")

    Q.decrease_key(source, 0)

    while not Q.is_empty():
        current_element = Q.extract_min()
        current_node = current_element.value
        dist[current_node] = current_element.key

        # this line stops the algorithim
        if current_node == destination:
            break

        for neighbour in G.adj[current_node]:
            if dist[current_node] + G.w(current_node, neighbour) < dist[neighbour]:
                Q.decrease_key(neighbour, dist[current_node] + G.w(current_node, neighbour))
                dist[neighbour] = dist[current_node] + G.w(current_node, neighbour)
                pred[neighbour] = current_node

    return dist

def experiment_2_1(G, stations):
    # final list to store results for all pairs of stations
    final = []
    station_ids = list(stations.keys())

    # run Dijkstra and A* for all pairs of stations
    for s in station_ids:
        for d in station_ids:
            if s != d:
                # start the timer
                # run Dijsktras 
                # end timer and calculate time difference
                start_dijkstra = time.perf_counter()
                dijkstra_result = dijkstra_to_destination(G, s, d)
                end_dijkstra = time.perf_counter()
                dijkstra_time = end_dijkstra - start_dijkstra

                # calculate the heuristic dictioanry
                h = calculate_heuristic(stations, d)

                # start the timer and run A* 
                # end timer and get time difference
                start_a_star = time.perf_counter()
                pred, path = a_star(G, s, d, h)
                end_a_star = time.perf_counter()
                a_star_time = end_a_star - start_a_star

                # we append the results for this pair of stations to the final list
                # note that the Djisktra times for different destination stations will be the same as we only run Dijkstra once per source station
                # if we ran Dijsktra for every station we would yeild the same results anyways and it will be very very inefficient 
                final.append({
                    "source": s,
                    "destination": d,
                    "dijkstra_time": dijkstra_time,
                    "a_star_time": a_star_time,
                    "dijkstra_distance": dijkstra_result[d],
                    "a_star_path": path
                })
    #returns our results
    return final

# this function will summarize our results
def summarize_experiment_2_1(results):
    total_dijkstra = 0
    total_a_star = 0
    a_star_faster = 0
    dijkstra_faster = 0
    same = 0

    # for each result value 
    for result in results:
        # extract the runtime for Dijkstra and A* from the result dictionary
        d_time = result["dijkstra_time"]
        a_time = result["a_star_time"]

        # we add the runtimes to the total runtime for each algorithm
        total_dijkstra += d_time
        total_a_star += a_time

        # here we compare runtimes and count how many times A* was faster
        # also count how many times they had same runtime
        if a_time < d_time:
            a_star_faster += 1
        elif d_time < a_time:
            dijkstra_faster += 1
        else:
            same += 1

    # we print the summary of our results
    print("Number of results:", len(results))
    print("Average Dijkstra runtime:", total_dijkstra / len(results))
    print("Average A* runtime:", total_a_star / len(results))
    print("Pairs where A* was faster:", a_star_faster)
    print("Pairs where Dijkstra was faster:", dijkstra_faster)
    print("Pairs where they were equal:", same)

# this function plots the results
def plot_experiment_2_1(results):
    dijkstra_times = []
    a_star_times = []

    # create lists for x and y values for the scatter plot
    for result in results:
        dijkstra_times.append(result["dijkstra_time"])
        a_star_times.append(result["a_star_time"])

    #create scatter plot
    plt.figure(figsize=(10, 8))
    plt.scatter(dijkstra_times, a_star_times, alpha=0.35, s=12)

    # plot the middle line
    max_time = max(max(dijkstra_times), max(a_star_times))
    plt.plot([0, max_time], [0, max_time], linestyle="--", linewidth=1)

    plt.xscale("log")
    plt.yscale("log")

    plt.xlim(0.0002, 0.03)
    plt.ylim(0.0002, 0.03)

    plt.xticks([0.0002, 0.0005, 0.001, 0.005, 0.01, 0.02],
               ["0.0002", "0.0005", "0.001", "0.005", "0.01", "0.02"])
    plt.yticks([0.0002, 0.0005, 0.001, 0.005, 0.01, 0.02],
               ["0.0002", "0.0005", "0.001", "0.005", "0.01", "0.02"])

    plt.xlabel("Dijkstra Runtime (seconds, log scale)")
    plt.ylabel("A* Runtime (seconds, log scale)")
    plt.title("Experiment 2.1: Dijkstra vs A* Runtime for All Station Pairs")
    plt.grid(True, alpha=0.3)
    plt.tight_layout()
    # save the graph
    plt.savefig("experiment_2_1_plot.png", dpi=300, bbox_inches="tight")
    plt.show()

# this function runs entire experiment 2.1
def run_experiment_2_1(stations_file, connections_file):
    # read the csv files
    stations = read_london_stations(stations_file)
    connections = read_london_connections(connections_file)
    #crete the graph
    G = create_graph(stations, connections)
    #obtain the results
    results = experiment_2_1(G, stations)
    #provide a summary
    summarize_experiment_2_1(results)
    #plot the graph
    plot_experiment_2_1(results)

    return results

#-------------------Experiment 2.2------------------

# in this experiment we are compating the algorithims on different types of trips
# have the the same line trips, adjacent line trips (one transfer), and several transfer trips

# this function builds a dictionary that maps each edge (connection between two stations) to the lines that run on that edge
# so we know what lines run between any two stations that are connected
# this is needed for identifying the type of trip

def build_edge_to_lines(connections):
    edge_to_lines = {}

    # check every connection in the list
    for connection in connections:
        s1 = connection["station1"]
        s2 = connection["station2"]
        line = connection["line"]

        # check if the edge (s1, s2) is already in the dictionary, if not we add it with an empty set as value
        if (s1, s2) not in edge_to_lines:
            edge_to_lines[(s1, s2)] = set()
        # we do the same for the edge (s2, s1) as we are creating an undirected graph
        if (s2, s1) not in edge_to_lines:
            edge_to_lines[(s2, s1)] = set()

        # we add the line to the set of lines for both edges (s1, s2) and (s2, s1)
        edge_to_lines[(s1, s2)].add(line)
        edge_to_lines[(s2, s1)].add(line)

    return edge_to_lines

# This function counts the number of lines used in a given path
# this will help identify the type of trip
# we will use the edge_to_lines dictionary to get the lines that run between each pair of stations in the path

def count_lines_used(path, edge_to_lines):
    # if the path has less than 2 stations then we are not really travelling anywhere so we can return 0 lines used
    if len(path) < 2:
        return 0

    # create a set to store the unique lines used in the path
    lines_used = set()
    current_line = None

    # for each pair of consecutive stations in the path 
    # we get the lines that run between those stations using the edge_to_lines dictionary
    for i in range(len(path) - 1):
        u = path[i]
        v = path[i + 1]

        # get the lines that run between station u and station v
        possible_lines = edge_to_lines[(u, v)]

        # check if the current line we are on is in the possible lines for this edge, if so we stay on that line
        if current_line is not None and current_line in possible_lines:
            chosen_line = current_line
        # if not we have to transfer
        # so we choose any of the possible lines for this edge 
        else:
            chosen_line = next(iter(possible_lines))

        # add the chosen line to the set of lines used and update the current line
        lines_used.add(chosen_line)
        current_line = chosen_line

    # return the number of unique lines used in the path
    return len(lines_used)

# we use the count number of lines function to tell us the type of trip
def classify_trip(path, edge_to_lines):
    num_lines = count_lines_used(path, edge_to_lines)

    if num_lines == 1:
        return "same line"
    elif num_lines == 2:
        return "adjacent lines"
    else:
        return "several transfers"

# this is the actual experiment function
def experiment_2_2(G, stations, connections):
    # create the list for results and get the station ids and the edge to lines dictionary
    final = []
    station_ids = list(stations.keys())
    edge_to_lines = build_edge_to_lines(connections)

    # for every pair of stations
    for s in station_ids:
        for d in station_ids:
            if s != d:
                # run and record runtime of Dijkstra for source and destination station
                start_dijkstra = time.perf_counter()
                dijkstra_result = dijkstra_to_destination(G, s, d)
                end_dijkstra = time.perf_counter()
                dijkstra_time = end_dijkstra - start_dijkstra

                # calculate heuristic dictionary for destination station
                h = calculate_heuristic(stations, d)

                # run and record runtime of A* for source and destination station
                start_a_star = time.perf_counter()
                pred, path = a_star(G, s, d, h)
                end_a_star = time.perf_counter()
                a_star_time = end_a_star - start_a_star

                # use the classify trip function to classify the type of trip based on the path returned by A*
                trip_type = classify_trip(path, edge_to_lines)

                #append final results 
                final.append({
                    "source": s,
                    "destination": d,
                    "trip_type": trip_type,
                    "dijkstra_time": dijkstra_time,
                    "a_star_time": a_star_time,
                    "dijkstra_distance": dijkstra_result[d],
                    "a_star_path": path
                })

    return final

# in this function we summarize our results
def summarize_experiment_2_2(results):
    
    #group the results by trip type
    groups = {
        "same line": [],
        "adjacent lines": [],
        "several transfers": []
    }

    for result in results:
        trip_type = result["trip_type"]
        groups[trip_type].append(result)

    summary = {}

    # for each trip type
    for trip_type in groups:
        group = groups[trip_type]

        total_dijkstra = 0
        total_a_star = 0
        total_improvement = 0

        # calculate the average runtime for Dijkstra and A* for this trip type 
        # calculate the average improvement of A* over Dijkstra
        for result in group:
            d_time = result["dijkstra_time"]
            a_time = result["a_star_time"]

            total_dijkstra += d_time
            total_a_star += a_time
            total_improvement += (d_time - a_time)

        summary[trip_type] = {
            "count": len(group),
            "avg_dijkstra": total_dijkstra / len(group),
            "avg_a_star": total_a_star / len(group),
            "avg_improvement": total_improvement / len(group)
        }
        #print results of each trip type
        print("Category:", trip_type)
        print("Number of pairs:", summary[trip_type]["count"])
        print("Average Dijkstra runtime:", summary[trip_type]["avg_dijkstra"])
        print("Average A* runtime:", summary[trip_type]["avg_a_star"])
        print("Average improvement (Dijkstra - A*):", summary[trip_type]["avg_improvement"])
        print()

    return summary

# use the summary function ot create a bar chart
def plot_experiment_2_2(summary):
    # create lists for x and y values for the bar chart
    categories = ["same line", "adjacent lines", "several transfers"]
    dijkstra_avgs = [summary[category]["avg_dijkstra"] for category in categories]
    a_star_avgs = [summary[category]["avg_a_star"] for category in categories]

    # intialize bar plot stuff
    x = [0, 1, 2]
    width = 0.35

    #create bar plot
    plt.figure(figsize=(10, 6))
    plt.bar([i - width/2 for i in x], dijkstra_avgs, width=width, label="Dijkstra")
    plt.bar([i + width/2 for i in x], a_star_avgs, width=width, label="A*")

    plt.xticks(x, categories)
    plt.xlabel("Trip Type")
    plt.ylabel("Average Runtime (seconds)")
    plt.title("Experiment 2.2: Average Runtime by Trip Type")
    plt.legend()
    plt.grid(True, axis="y", alpha=0.3)
    plt.tight_layout()
    # save the graph
    plt.savefig("experiment_2_2_plot.png", dpi=300, bbox_inches="tight")
    plt.show()

# function to run the experiment
def run_experiment_2_2(stations_file, connections_file):
    # read the files
    stations = read_london_stations(stations_file)
    connections = read_london_connections(connections_file)
    #create the graph
    G = create_graph(stations, connections)
    # run experiment
    results = experiment_2_2(G, stations, connections)
    #summarize results
    summary = summarize_experiment_2_2(results)
    #plot graph
    plot_experiment_2_2(summary)

    return results

#-------------------Experiment 2.3 ------------------

# in this experiment we are testing to see if the distance between source and destination stations has an impact
# we look at pairs that are close together, pairs that are far apart, and pairs that are medium distance apart
# We will organize this using the distance between stations as calculated by the distance_stations function 

# in this function we calculate distance groups for all pairs of stations 
# return the cutoff values for close, medium, and far groups
def get_distance_groups(stations):
    
    # initialize list to store distances for all pairs of stations
    pair_distances = []

    station_ids = list(stations.keys())

    for s in station_ids:
        for d in station_ids:
            if s != d:
                #calculate distance and add to list
                dist = distance_stations(stations, s, d)
                pair_distances.append(dist)

    # sort the list of distance becasue we need cutoff values
    pair_distances.sort()

    # here we calculate cutoff values
    # we take the distance at 1/3 of the way through list 
    # this is border between close and medium groups
    # we take the distance at 2/3 of the way through list
    # this is the border between medium and far groups
    n = len(pair_distances)
    close_cutoff = pair_distances[n // 3]
    far_cutoff = pair_distances[(2 * n) // 3]

    return close_cutoff, far_cutoff

# this function helps us organize the distance pairs
def classify_distance(distance, close_cutoff, far_cutoff):
    # check all pairs
    # if distance is less than or equal to close cutoff we classify as close
    if distance <= close_cutoff:
        return "close"
    # if distance is less than or equal to far cutoff we classify as medium
    elif distance <= far_cutoff:
        return "medium"
    #otherwise we classify as far
    else:
        return "far"

# this is the experiment function
# not much different here
def experiment_2_3_distance_groups(G, stations):
    final = []
    station_ids = list(stations.keys())

    # calculate close and far cutoff values here
    close_cutoff, far_cutoff = get_distance_groups(stations)

    for s in station_ids:
        for d in station_ids:
            if s != d:
                start_dijkstra = time.perf_counter()
                dijkstra_result = dijkstra_to_destination(G, s, d)
                end_dijkstra = time.perf_counter()
                dijkstra_time = end_dijkstra - start_dijkstra

                h = calculate_heuristic(stations, d)

                start_a_star = time.perf_counter()
                pred, path = a_star(G, s, d, h)
                end_a_star = time.perf_counter()
                a_star_time = end_a_star - start_a_star

                # calculate the distances
                direct_distance = distance_stations(stations, s, d)
                # classify the distance into close, medium, or far groups using the classify_distance function
                distance_group = classify_distance(direct_distance, close_cutoff, far_cutoff)

                final.append({
                    "source": s,
                    "destination": d,
                    "distance_group": distance_group,
                    "direct_distance": direct_distance,
                    "dijkstra_time": dijkstra_time,
                    "a_star_time": a_star_time,
                    "dijkstra_distance": dijkstra_result[d],
                    "a_star_path": path
                })

    return final

# summarize experiment 3 function, nothing special here thats new
def summarize_experiment_2_3(results):
    groups = {
        "close": [],
        "medium": [],
        "far": []
    }

    for result in results:
        distance_group = result["distance_group"]
        groups[distance_group].append(result)

    summary = {}

    for distance_group in groups:
        group = groups[distance_group]

        total_dijkstra = 0
        total_a_star = 0
        total_improvement = 0
        total_direct_distance = 0

        for result in group:
            d_time = result["dijkstra_time"]
            a_time = result["a_star_time"]

            total_dijkstra += d_time
            total_a_star += a_time
            total_improvement += (d_time - a_time)
            total_direct_distance += result["direct_distance"]

        summary[distance_group] = {
            "count": len(group),
            "avg_dijkstra": total_dijkstra / len(group),
            "avg_a_star": total_a_star / len(group),
            "avg_improvement": total_improvement / len(group),
            "avg_direct_distance": total_direct_distance / len(group)
        }

        print("Category:", distance_group)
        print("Number of pairs:", summary[distance_group]["count"])
        print("Average direct distance:", summary[distance_group]["avg_direct_distance"])
        print("Average Dijkstra runtime:", summary[distance_group]["avg_dijkstra"])
        print("Average A* runtime:", summary[distance_group]["avg_a_star"])
        print("Average improvement (Dijkstra - A*):", summary[distance_group]["avg_improvement"])
        print()

    return summary

# bar chart function for experiment 3, nothing new here
def plot_experiment_2_3(summary):
    categories = ["close", "medium", "far"]
    dijkstra_avgs = [summary[category]["avg_dijkstra"] for category in categories]
    a_star_avgs = [summary[category]["avg_a_star"] for category in categories]

    x = [0, 1, 2]
    width = 0.35

    plt.figure(figsize=(10, 6))
    plt.bar([i - width/2 for i in x], dijkstra_avgs, width=width, label="Dijkstra")
    plt.bar([i + width/2 for i in x], a_star_avgs, width=width, label="A*")

    plt.xticks(x, categories)
    plt.xlabel("Station Distance Group")
    plt.ylabel("Average Runtime (seconds)")
    plt.title("Experiment 3: Average Runtime by Source-Destination Distance")
    plt.legend()
    plt.grid(True, axis="y", alpha=0.3)
    plt.tight_layout()
    plt.savefig("experiment_3_plot.png", dpi=300, bbox_inches="tight")
    plt.show()

# run experiment 3
def run_experiment_2_3(stations_file, connections_file):
    # read files
    stations = read_london_stations(stations_file)
    connections = read_london_connections(connections_file)
    #create graph
    G = create_graph(stations, connections)
    # get results
    results = experiment_2_3_distance_groups(G, stations)
    #get summary
    summary = summarize_experiment_2_3(results)
    #plot graph
    plot_experiment_2_3(summary)

    return results

#-------------------Experiment 2.4------------------

#in this experiment we compare the number of nodes explored by Dijkstra and A* for all pairs of stations
# we will need to modify our Dijkstra and A* functions to count the number of nodes explored

#modified Djisktra
def dijkstra_with_count(G, source, destination):
    pred = {}
    dist = {}
    Q = min_heap.MinHeap([])
    nodes = list(G.adj.keys())

    # nodes explored counter
    nodes_explored = 0

    for node in nodes:
        Q.insert(min_heap.Element(node, float("inf")))
        dist[node] = float("inf")

    Q.decrease_key(source, 0)

    while not Q.is_empty():
        current_element = Q.extract_min()
        current_node = current_element.value
        dist[current_node] = current_element.key
        # whenever we extract a node from the priority queue we are exploring that node
        # therefore we increment the nodes explored counter
        nodes_explored += 1

        if current_node == destination:
            break

        for neighbour in G.adj[current_node]:
            if dist[current_node] + G.w(current_node, neighbour) < dist[neighbour]:
                Q.decrease_key(neighbour, dist[current_node] + G.w(current_node, neighbour))
                dist[neighbour] = dist[current_node] + G.w(current_node, neighbour)
                pred[neighbour] = current_node

    # also return counter
    return dist, nodes_explored

# modified A*
def a_star_with_count(G, s, d, h):
    pred = {}
    dist = {}
    Q = min_heap.MinHeap([])
    nodes = list(G.adj.keys())

    #nodes explored counter
    nodes_explored = 0

    for node in nodes:
        Q.insert(min_heap.Element(node, float("inf")))
        dist[node] = float("inf")

    dist[s] = 0
    Q.decrease_key(s, h[s])

    while not Q.is_empty():
        current_element = Q.extract_min()
        current_node = current_element.value
        # whenevr we extract a node from the priority queue we are exploring
        # therefore increment the nodes explored counter
        nodes_explored += 1

        if current_node == d:
            break

        for neighbour in G.adj[current_node]:
            new_dist = dist[current_node] + G.w(current_node, neighbour)

            if new_dist < dist[neighbour]:
                dist[neighbour] = new_dist
                pred[neighbour] = current_node
                Q.decrease_key(neighbour, new_dist + h[neighbour])

    path = []

    if s == d:
        path = [s]
    elif d in pred:
        current = d
        while current != s:
            path.append(current)
            current = pred[current]
        path.append(s)
        path.reverse()

    # also returns nodes explored
    return pred, path, nodes_explored

# this is core experiment 4
def experiment_2_4_nodes_explored(G, stations):
    final = []
    station_ids = list(stations.keys())

    for s in station_ids:
        for d in station_ids:
            if s != d:
                # run Dijkstra a
                dijkstra_result, dijkstra_nodes = dijkstra_with_count(G, s, d)

                # calculate heuristic and run A*
                h = calculate_heuristic(stations, d)
                pred, path, a_star_nodes = a_star_with_count(G, s, d, h)

                final.append({
                    "source": s,
                    "destination": d,
                    "dijkstra_nodes": dijkstra_nodes,
                    "a_star_nodes": a_star_nodes,
                    "dijkstra_distance": dijkstra_result[d],
                    "a_star_path": path
                })

    return final

# plotting function this is a scatter plot
def plot_experiment_2_4(results):
    dijkstra_nodes = []
    a_star_nodes = []

    for result in results:
        dijkstra_nodes.append(result["dijkstra_nodes"])
        a_star_nodes.append(result["a_star_nodes"])

    plt.figure(figsize=(10, 8))
    plt.scatter(dijkstra_nodes, a_star_nodes, alpha=0.2, s=8)

    max_nodes = max(max(dijkstra_nodes), max(a_star_nodes))
    plt.plot([0, max_nodes], [0, max_nodes], linestyle="--", linewidth=1)

    plt.xlabel("Dijkstra Nodes Explored")
    plt.ylabel("A* Nodes Explored")
    plt.title("Experiment 4: Dijkstra vs A* Nodes Explored for All Station Pairs")
    plt.grid(True, alpha=0.3)
    plt.tight_layout()
    plt.savefig("experiment_4_plot.png", dpi=300, bbox_inches="tight")
    plt.show()

# summarize experiment function
# not much new very similar to ex2.1
def summarize_experiment_2_4(results):
    total_dijkstra_nodes = 0
    total_a_star_nodes = 0
    total_improvement = 0
    a_star_better = 0
    dijkstra_better = 0
    same = 0

    for result in results:
        d_nodes = result["dijkstra_nodes"]
        a_nodes = result["a_star_nodes"]

        total_dijkstra_nodes += d_nodes
        total_a_star_nodes += a_nodes
        total_improvement += (d_nodes - a_nodes)

        if a_nodes < d_nodes:
            a_star_better += 1
        elif d_nodes < a_nodes:
            dijkstra_better += 1
        else:
            same += 1

    print("Number of pairs:", len(results))
    print("Average Dijkstra nodes explored:", total_dijkstra_nodes / len(results))
    print("Average A* nodes explored:", total_a_star_nodes / len(results))
    print("Average improvement (Dijkstra - A*):", total_improvement / len(results))
    print("Pairs where A* explored fewer nodes:", a_star_better)
    print("Pairs where Dijkstra explored fewer nodes:", dijkstra_better)
    print("Pairs where they explored the same number:", same)

# run function for experiment 4
def run_experiment_2_4(stations_file, connections_file):
    # read files
    stations = read_london_stations(stations_file)
    connections = read_london_connections(connections_file)
    # create graph
    G = create_graph(stations, connections)
    # get results
    results = experiment_2_4_nodes_explored(G, stations)
    # create summary
    summarize_experiment_2_4(results)
    # plot results
    plot_experiment_2_4(results)

    return results

#-------------------Part 4------------------

#-------------------Code Refactor-------------------

# we are reorganizing the code to match the UML class diagram provided in the task sheet
# the UML has three main layers:
#   1. ShortPathFinder - the top level context class that a user interacts with
#   2. Graph hierarchy - Graph (abstract) -> WeightedGraph -> HeuristicGraph
#   3. SPAlgorithm hierarchy - SPAlgorithm (abstract) -> Dijkstra, Bellman_Ford, A_Star

# we import ABC and abstractmethod from the abc module to implement abstract classes
# python does not have a native "interface" keyword like java does
# instead we use ABCs (Abstract Base Classes) to get the same effect
# any class that inherits from an ABC and does not implement all the abstract methods
# will raise a TypeError when you try to instantiate it, which is the same enforcement java gives at compile time
from abc import ABC, abstractmethod


# -------------------Graph Abstract Class-------------------

# this is the abstract base class for all graphs in our system
# it defines the interface that every graph implementation must follow
# the angle brackets <Graph> in the UML diagram mean it is abstract/interface
# the methods here are all abstract, meaning subclasses MUST implement them
# we use the @abstractmethod decorator to enforce this

class Graph(ABC):

    # this method should return a list of nodes that are adjacent to the given node
    # in other words, the nodes that have a direct edge coming from the given node
    @abstractmethod
    def get_adj_nodes(self, node: int) -> list:
        pass

    # this method should add a node to the graph
    @abstractmethod
    def add_node(self, node: int):
        pass

    # this method should add a directed weighted edge from start to end with weight w
    @abstractmethod
    def add_edge(self, start: int, end: int, w: float):
        pass

    # this method should return the total number of nodes in the graph
    @abstractmethod
    def get_num_nodes(self) -> int:
        pass

    # this method should return the weight of the edge between node1 and node2
    # in the base Graph class this is abstract
    # WeightedGraph overrides it with a concrete implementation that takes two nodes
    @abstractmethod
    def w(self, node1: int, node2: int) -> float:
        pass


# -------------------WeightedGraph-------------------

# WeightedGraph is a concrete implementation of the Graph abstract class
# it stores the adjacency list and the weights of edges
# it uses private attributes (leading underscore) as the python convention for "internal use only"
# the rest of the application should use the public methods defined in the Graph interface

class WeightedGraph(Graph):

    def __init__(self):
        # _adj is the adjacency dictionary
        # the key is a node (integer) and the value is a list of nodes it has edges to
        self._adj = {}

        # _weights is the dictionary storing edge weights
        # the key is a tuple (node1, node2) and the value is the weight of that edge
        self._weights = {}

    # we add a property so that the existing a_star function from Part 2 can access adj directly
    # Part 2's a_star() uses G.adj to get the adjacency list, so we expose _adj through this property
    # this is also part of the adapter setup - it lets us pass a WeightedGraph or HeuristicGraph
    # into the original a_star function without changing that function at all
    @property
    def adj(self):
        # return the private adjacency dictionary
        return self._adj

    def get_adj_nodes(self, node: int) -> list:
        # return the list of neighbours for the given node
        # we use .get() with a default of empty list so we dont crash on unknown nodes
        return self._adj.get(node, [])

    def add_node(self, node: int):
        # only add the node if it doesnt already exist in the graph
        # this prevents accidentally wiping out its existing neighbour list
        if node not in self._adj:
            self._adj[node] = []

    def add_edge(self, start: int, end: int, w: float):
        # only add the edge if it doesnt already exist
        # this prevents duplicate neighbours in the adjacency list
        if end not in self._adj[start]:
            self._adj[start].append(end)
        # store the weight for this directed edge as a (start, end) tuple key
        self._weights[(start, end)] = w

    def get_num_nodes(self) -> int:
        # the number of nodes is just the number of keys in the adjacency dictionary
        return len(self._adj)

    def w(self, node1: int, node2: int) -> float:
        # return the weight of the edge from node1 to node2
        # if the edge doesnt exist we return infinity so the algorithms dont break
        return self._weights.get((node1, node2), float("inf"))

    def are_connected(self, node1: int, node2: int) -> bool:
        # helper method to check if there is a direct edge from node1 to node2
        # we check if node2 is in the adjacency list of node1
        return node2 in self._adj.get(node1, [])


# -------------------HeuristicGraph-------------------

# HeuristicGraph extends WeightedGraph by adding a heuristic dictionary
# this is needed for the A* algorithm which requires h(n) values for each node
# the heuristic is the estimated distance from each node to the destination
# the UML shows the heuristic attribute as private (-heuristic: Dict[int, float])
# so we use the leading underscore convention here

class HeuristicGraph(WeightedGraph):

    def __init__(self):
        # call the parent WeightedGraph constructor to set up _adj and _weights
        super().__init__()

        # _heuristic is the heuristic dictionary
        # the key is a node (integer) and the value is the estimated distance to the destination
        # this is empty by default and must be set before running A*
        self._heuristic = {}

    def get_heuristic(self) -> dict:
        # return the heuristic dictionary
        # the A_Star adapter will call this method to get the heuristic before running A*
        return self._heuristic

    def set_heuristic(self, h: dict):
        # set the heuristic dictionary
        # this should be called before running A* with a pre-calculated heuristic
        # for the London underground this would be the haversine distances to the destination
        self._heuristic = h


# -------------------SPAlgorithm Abstract Class-------------------

# this is the abstract base class for all shortest path algorithms
# the angle brackets <SPAlgorithm> in the UML mean it is abstract/interface
# every algorithm (Dijkstra, Bellman_Ford, A_Star) must implement calc_sp
# calc_sp takes a graph, source, and destination and returns the shortest path distance as a float

class SPAlgorithm(ABC):

    # this is the only method every algorithm must implement
    # it takes a graph, a source node, and a destination node
    # it returns the shortest path distance from source to dest as a float
    @abstractmethod
    def calc_sp(self, graph: Graph, source: int, dest: int) -> float:
        pass


# -------------------Dijkstra-------------------

# Dijkstra is a concrete implementation of the SPAlgorithm abstract class
# it implements Dijkstras algorithm using the Graph interface methods
# the implementation follows the same structure as the original dijkstra function from Part 1
# but uses get_adj_nodes() and w() from the Graph interface instead of directly accessing G.adj

class Dijkstra(SPAlgorithm):

    def calc_sp(self, graph: Graph, source: int, dest: int) -> float:

        # predecessor dictionary - not returned but useful for tracking paths internally
        pred = {}

        # distance dictionary - maps each node to its best known distance from source
        dist = {}

        # create the priority queue using the min heap from min_heap module
        Q = min_heap.MinHeap([])

        # get all the nodes from the graph using the private adjacency dict
        # we access _adj directly here because Graph interface doesnt have a get_all_nodes method
        nodes = list(graph._adj.keys())

        # initialize all nodes in the priority queue with infinite distance
        # and set all distances to infinity as we havent found any paths yet
        for node in nodes:
            Q.insert(min_heap.Element(node, float("inf")))
            dist[node] = float("inf")

        # the distance from source to itself is 0 so we decrease its key to 0
        Q.decrease_key(source, 0)

        # meat of the algorithm - keep going until there are no more nodes to process
        while not Q.is_empty():

            # extract the node with the smallest known distance from the priority queue
            current_element = Q.extract_min()
            current_node = current_element.value

            # update the distance dictionary with the finalized distance for this node
            dist[current_node] = current_element.key

            # for each neighbour of the current node
            for neighbour in graph.get_adj_nodes(current_node):

                # calculate the new potential distance to this neighbour
                # this is the distance to current node plus the edge weight to the neighbour
                new_dist = dist[current_node] + graph.w(current_node, neighbour)

                # if the new distance is shorter than what we already knew, update it
                if new_dist < dist[neighbour]:
                    # update the priority queue with the shorter distance
                    Q.decrease_key(neighbour, new_dist)
                    # update the distance dictionary
                    dist[neighbour] = new_dist
                    # update the predecessor dictionary
                    pred[neighbour] = current_node

        # return only the distance to the destination node
        # if the destination was unreachable it will still be infinity
        return dist.get(dest, float("inf"))


# -------------------Bellman_Ford-------------------

# Bellman_Ford is a concrete implementation of the SPAlgorithm abstract class
# it implements the Bellman-Ford algorithm using the Graph interface methods
# the implementation follows the same structure as the original bellman_ford function from Part 1
# Bellman-Ford can handle negative edge weights unlike Dijkstra

class Bellman_Ford(SPAlgorithm):

    def calc_sp(self, graph: Graph, source: int, dest: int) -> float:

        # distance dictionary - maps each node to its best known distance from source
        dist = {}

        # get all nodes from the graph
        nodes = list(graph._adj.keys())

        # initialize all distances to infinity
        for node in nodes:
            dist[node] = float("inf")

        # the distance from source to itself is 0
        dist[source] = 0

        # meat of the algorithm
        # we run V iterations where V is the number of nodes
        # in the worst case a shortest path has V - 1 edges
        # so V - 1 iterations is enough to find all shortest paths
        for _ in range(graph.get_num_nodes()):

            # for every node in the graph
            for node in nodes:

                # for every neighbour of that node
                for neighbour in graph.get_adj_nodes(node):

                    # calculate the new potential distance to the neighbour
                    new_dist = dist[node] + graph.w(node, neighbour)

                    # if we found a shorter path to the neighbour then update
                    if new_dist < dist[neighbour]:
                        dist[neighbour] = new_dist

        # return only the distance to the destination node
        return dist.get(dest, float("inf"))


# -------------------A_Star (Adapter)-------------------

# A_Star is a concrete implementation of the SPAlgorithm abstract class
# but unlike Dijkstra and Bellman_Ford, A_Star is implemented as an ADAPTER
# this means it does NOT rewrite the A* logic
# instead it adapts the existing a_star() function from Part 2 to fit the SPAlgorithm interface

# why do we need an adapter here?
# the Part 2 a_star function has this signature:
#     a_star(G, s, d, h) -> (pred, path)
# but the SPAlgorithm interface requires:
#     calc_sp(graph, source, dest) -> float
# these two interfaces are incompatible - different inputs and different outputs
# the adapter bridges this gap without changing either function

# to make this work we also need the heuristic h
# so this class requires the graph passed to it to be a HeuristicGraph
# that way we can call graph.get_heuristic() to get h before calling a_star()

class A_Star(SPAlgorithm):

    def calc_sp(self, graph: HeuristicGraph, source: int, dest: int) -> float:

        # get the heuristic dictionary from the HeuristicGraph
        # this is the estimated distance from every station to the destination
        # the a_star function from Part 2 needs this as its h parameter
        h = graph.get_heuristic()

        # call the original a_star function from Part 2 (defined above in this file)
        # this is the adapter pattern in action - we are calling the old interface from the new one
        # a_star expects G, s, d, h and returns (pred, path)
        # our graph object works here because WeightedGraph exposes .adj property and .w() method
        # which is exactly what the Part 2 a_star() accesses internally
        pred, path = a_star(graph, source, dest, h)

        # the SPAlgorithm interface requires us to return a float (the path distance)
        # but a_star() returns a path (list of nodes) not a distance
        # so we need to compute the total distance by walking the path and summing edge weights

        # edge case: if the path is empty the destination was unreachable
        if not path:
            # if source and destination are the same the distance is 0
            if source == dest:
                return 0.0
            # otherwise the destination is unreachable so we return infinity
            return float("inf")

        # compute the total path distance by summing the weight of each edge in the path
        total_distance = 0.0

        # walk through each consecutive pair of nodes in the path
        for i in range(len(path) - 1):
            # add the weight of the edge from path[i] to path[i+1]
            total_distance += graph.w(path[i], path[i + 1])

        # return the total distance as a float as required by the SPAlgorithm interface
        return total_distance


# -------------------ShortPathFinder-------------------

# ShortPathFinder is the top-level context class that the user interacts with
# it holds a reference to a Graph and an SPAlgorithm
# this follows the STRATEGY design pattern
#   - the algorithm can be swapped at runtime without changing any other code
#   - you can use the same graph with Dijkstra, then switch to A* by just calling set_algorithm again
# the user does not need to know how the algorithm works internally
# they just call calc_short_path(source, dest) and get back a distance

class ShortPathFinder:

    def __init__(self):
        # initialize with no graph and no algorithm
        # both must be set before calling calc_short_path
        self._graph = None
        self._algorithm = None

    def set_graph(self, graph: Graph):
        # set the graph that the algorithm will run on
        # graph must be an instance of Graph or one of its subclasses (WeightedGraph, HeuristicGraph)
        self._graph = graph

    def set_algorithm(self, algorithm: SPAlgorithm):
        # set the algorithm to use for finding shortest paths
        # algorithm must be an instance of SPAlgorithm (Dijkstra, Bellman_Ford, or A_Star)
        self._algorithm = algorithm

    def calc_short_path(self, source: int, dest: int) -> float:
        # check that both graph and algorithm have been set before running
        # if either is missing we raise a RuntimeError with a helpful message
        if self._graph is None:
            raise RuntimeError("No graph has been set. Call set_graph() first.")
        if self._algorithm is None:
            raise RuntimeError("No algorithm has been set. Call set_algorithm() first.")

        # delegate to the algorithm's calc_sp method
        # this is the strategy pattern - ShortPathFinder does not know which algorithm is running
        # it just calls calc_sp and returns whatever the algorithm gives back
        return self._algorithm.calc_sp(self._graph, source, dest)

#-------------------Running Tests-------------------

# please uncomment the tests you want to run
# make sure to have the london_stations.csv and london_connections.csv files in the same directory as this script for the experiments

# Experiment Suite 1 

#experiment_1_1_vary_k()
#experiment_1_2_vary_graph_size()
#experiment_1_3_vary_density()

# Mystery Algotihim Testing

#experiment1_correctness()
#experiment2_negative_weights()
#experiment3_complexity()

# A* Testing

# test_a_star()

#Experiment Suite 2

#run_experiment_2_1("london_stations.csv", "london_connections.csv")
#run_experiment_2_2("london_stations.csv", "london_connections.csv")
#run_experiment_2_3("london_stations.csv", "london_connections.csv")
#run_experiment_2_4("london_stations.csv", "london_connections.csv")

#finish
