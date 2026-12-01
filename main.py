import json
from pathlib import Path

from parcel_manager import load_parcels, display_parcels, get_total_weight
from sorting import sort_parcels
from knapsack import knapsack
from graph import create_graph, dijkstra
from route_planner import nearest_neighbour


def save_parcels(parcels, path):
    with open(path, "w") as file:
        json.dump(parcels, file, indent=4)


def save_graph(graph, path):
    with open(path, "w") as file:
        json.dump(graph, file, indent=4)


def load_graph(path):
    if not path.exists():
        graph = create_graph()
        save_graph(graph, path)
        return graph

    with open(path, "r") as file:
        return json.load(file)

def add_new_parcel(parcels, path, graph):
    print("\n========== ADD NEW PARCEL ==========")

    parcel_id = input("Enter Parcel ID: ").strip()

    if not parcel_id or any(p["parcel_id"] == parcel_id for p in parcels):
        print("Invalid or duplicate Parcel ID!")
        return False

    name = input("Enter Recipient Name: ").strip()
    destination = input("Enter Destination: ").strip()

    if not name or destination not in graph:
        print("Invalid name or destination!")
        return False

    try:
        priority = int(input("Enter Priority: "))
        deadline = input("Enter Deadline: ").strip()
        weight = int(input("Enter Weight (kg): "))
        value = int(input("Enter Parcel Value: "))

        if priority < 0 or weight <= 0 or value < 0 or not deadline:
            print("Invalid parcel details!")
            return False

    except ValueError:
        print("Enter valid numeric values!")
        return False

    parcel = {
        "parcel_id": parcel_id,
        "name": name,
        "destination": destination,
        "priority": priority,
        "deadline": deadline,
        "weight": weight,
        "value": value
    }

    parcels.append(parcel)
    save_parcels(parcels, path)
    print("New parcel added successfully!")
    return True


def add_new_location(graph, path):
    location = input("Enter new location: ").strip()

    if not location or location in graph:
        print("Invalid or existing location.")
        return

    graph[location] = {}

    while True:
        existing = input("Connect to location (or 'done'): ").strip()

        if existing.lower() == "done":
            break

        if existing not in graph or existing == location:
            print("Invalid location.")
            continue

        try:
            distance = float(input("Enter distance: "))
            if distance <= 0:
                print("Distance must be positive.")
                continue
        except ValueError:
            print("Enter a valid distance.")
            continue

        graph[location][existing] = distance
        graph[existing][location] = distance

    if not graph[location]:
        del graph[location]
        print("Location not added because no connections were provided.")
        return

    save_graph(graph, path)
    print(f"{location} added successfully!")

def change_capacity(capacity):
    print("\nCurrent Capacity:", capacity, "kg")

    try:
        new_capacity = int(input("Enter New Capacity (kg): "))
        if new_capacity <= 0:
            print("Capacity must be positive!")
            return capacity

        print("Vehicle capacity updated!")
        return new_capacity

    except ValueError:
        print("Enter a valid whole number!")
        return capacity


def show_sorted(parcels):
    sorted_parcels = sort_parcels(parcels)

    print("\n========== SORTED PARCELS ==========")
    for p in sorted_parcels:
        print(
            p["parcel_id"], "| Recipient:", p["name"],
            "| Priority:", p["priority"], "| Deadline:", p["deadline"]
        )

    return sorted_parcels


def show_packing(sorted_parcels, capacity):
    selected, weight, value = knapsack(sorted_parcels, capacity)

    print("\n========== OPTIMAL PACKING PLAN ==========")

    for p in selected:
        print(
            p["parcel_id"], "| Recipient:", p["name"],
            "| Destination:", p["destination"],
            "| Weight:", p["weight"], "kg", "| Value:", p["value"]
        )

    print("\nVehicle Capacity:", capacity, "kg")
    print("Selected Weight:", weight, "kg")
    print("Total Parcel Value:", value)

    return selected, weight, value


def show_shortest_paths(graph, selected):
    distances, previous = dijkstra(graph, "W")

    print("\n========== SHORTEST PATHS ==========")

    for destination in dict.fromkeys(p["destination"] for p in selected):
        if destination not in distances or distances[destination] == float("inf"):
            print(destination, ": Not reachable")
        else:
            print(
                "Warehouse to", destination,
                "| Distance:", distances[destination], "km"
            )


def show_route(graph, selected):
    destinations = list(dict.fromkeys(
        p["destination"] for p in selected
    ))

    try:
        route, distance, complete_path = nearest_neighbour(
            graph, "W", destinations
        )

        print("\n========== FINAL DELIVERY ROUTE ==========")
        print("Delivery Order:", " -> ".join(route))
        print("Computed Graph Path:", " -> ".join(complete_path))
        print("Total Route Distance:", distance, "km")
        return distance

    except (KeyError, TypeError, ValueError) as error:
        print("Unable to generate route:", error)
        return None


def main():
    base_dir = Path(__file__).resolve().parent
    data_dir = base_dir / "datasets"
    data_dir.mkdir(exist_ok=True)

    parcel_path = data_dir / "small_dataset.json"
    graph_path = data_dir / "graph.json"

    parcels = load_parcels(parcel_path) if parcel_path.exists() else []

    try:
        for p in parcels:
            p["priority"] = int(p["priority"])
            p["deadline"] = str(p["deadline"])
            weight = float(p["weight"])

            if not weight.is_integer():
                raise ValueError("Knapsack requires whole-number parcel weights.")

            p["weight"] = int(weight)
            p["value"] = int(p["value"])

    except (ValueError, KeyError) as error:
        print("Invalid parcel data:", error)
        return

    graph = load_graph(graph_path)

    if "W" not in graph:
        print("Warehouse node W is missing!")
        return

    capacity = 10
    sorted_parcels = None
    selected = None
    selected_weight = 0
    total_value = 0

    while True:
        print("\n========== MINI COURIER PLANNER ==========")
        print("1. Display All Parcels")
        print("2. Add New Parcel")
        print("3. Sort Parcels (Merge Sort)")
        print("4. Generate Packing Plan (Knapsack)")
        print("5. Calculate Shortest Paths (Dijkstra)")
        print("6. Generate Delivery Route (Nearest Neighbour)")
        print("7. Run Complete Courier Planner")
        print("8. Add New Location")
        print("9. Change Vehicle Capacity")
        print("10. View Available Locations")
        print("11. View Vehicle Capacity")
        print("12. Exit")

        choice = input("\nEnter your choice (1-12): ").strip()

        if choice == "1":
            if parcels:
                display_parcels(parcels)
            else:
                print("No parcels available!")

        elif choice == "2":
            if add_new_parcel(parcels, parcel_path, graph):
                sorted_parcels = None
                selected = None
                selected_weight = 0
                total_value = 0

        elif choice == "3":
            if parcels:
                sorted_parcels = show_sorted(parcels)
            else:
                print("No parcels available!")

        elif choice == "4":
            if not parcels:
                print("No parcels available!")
                continue

            if sorted_parcels is None:
                sorted_parcels = show_sorted(parcels)

            selected, selected_weight, total_value = show_packing(
                sorted_parcels, capacity
            )

        elif choice == "5":
            if selected is None:
                print("Generate the packing plan first!")
            elif selected:
                show_shortest_paths(graph, selected)
            else:
                print("No parcels selected for delivery!")

        elif choice == "6":
            if selected is None:
                print("Generate the packing plan first!")
            elif selected:
                show_route(graph, selected)
            else:
                print("No parcels selected for delivery!")

        elif choice == "7":
            if not parcels:
                print("No parcels available!")
                continue

            sorted_parcels = show_sorted(parcels)
            selected, selected_weight, total_value = show_packing(
                sorted_parcels, capacity
            )

            if not selected:
                print("No parcels selected for delivery!")
                continue

            show_shortest_paths(graph, selected)
            distance = show_route(graph, selected)

            if distance is not None:
                print("\n========== COURIER PLANNER SUMMARY ==========")
                print("Total Available Parcels:", len(parcels))
                print("Selected Parcels:", len(selected))
                print("Total Original Weight:", get_total_weight(parcels), "kg")
                print("Vehicle Capacity:", capacity, "kg")
                print("Selected Weight:", selected_weight, "kg")
                print("Maximum Selected Value:", total_value)
                print("Final Delivery Distance:", distance, "km")

        elif choice == "8":
            if add_new_location(graph, graph_path):
                print("Updated graph saved successfully!")

        elif choice == "9":
            old_capacity = capacity
            capacity = change_capacity(capacity)

            if capacity != old_capacity:
                selected = None
                selected_weight = 0
                total_value = 0

        elif choice == "10":
            print("\n========== AVAILABLE LOCATIONS ==========\n")

            for location, connections in graph.items():
                print(f"{location}")

                for neighbour, distance in connections.items():
                    print(f"  -> {neighbour}: {distance} km")

        elif choice == "11":
            print("\nCurrent Vehicle Capacity:", capacity, "kg")

        elif choice == "12":
            print("Thank you for using Mini Courier Planner!")
            break

        else:
            print("Invalid choice! Enter a number from 1 to 12.")


if __name__ == "__main__":
    main()
