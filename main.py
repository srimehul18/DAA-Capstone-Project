
from pathlib import Path

from parcel_manager import (
    load_parcels,
    display_parcels,
    get_total_weight
)

from sorting import sort_parcels
from knapsack import knapsack
from graph import create_graph, dijkstra
from route_planner import nearest_neighbour


def main():

    BASE_DIR = Path(__file__).resolve().parent
    dataset_path = BASE_DIR / "datasets" / "small_dataset.json"

    parcels = load_parcels(dataset_path)

    if not parcels:
        print("No parcels available. Exiting.")
        return

    capacity = 10
    graph = create_graph()

    sorted_parcels = None
    selected = None
    selected_weight = 0
    total_value = 0

    while True:

        print("\n========== MINI COURIER PLANNER ==========")
        print("1. Display All Parcels")
        print("2. Sort Parcels (Merge Sort)")
        print("3. Generate Packing Plan (Knapsack)")
        print("4. Calculate Shortest Paths (Dijkstra)")
        print("5. Generate Delivery Route (Nearest Neighbour)")
        print("6. Run Complete Courier Planner")
        print("7. Exit")

        choice = input("\nEnter your choice (1-7): ")

        # 1. Display all parcels
        if choice == "1":

            print("\n========== AVAILABLE PARCELS ==========")
            display_parcels(parcels)

        # 2. Sort parcels
        elif choice == "2":

            sorted_parcels = sort_parcels(parcels)

            print("\n========== SORTED PARCELS ==========")

            for parcel in sorted_parcels:
                print(
                    parcel["parcel_id"],
                    "| Recipient:", parcel["name"],
                    "| Priority:", parcel["priority"],
                    "| Deadline:", parcel["deadline"]
                )

        # 3. Knapsack
        elif choice == "3":

            if sorted_parcels is None:
                sorted_parcels = sort_parcels(parcels)

            selected, selected_weight, total_value = knapsack(
                sorted_parcels, capacity
            )

            print("\n========== OPTIMAL PACKING PLAN ==========")

            for parcel in selected:
                print(
                    parcel["parcel_id"],
                    "| Recipient:", parcel["name"],
                    "| Destination:", parcel["destination"],
                    "| Weight:", parcel["weight"], "kg",
                    "| Value:", parcel["value"]
                )

            print("\nVehicle Capacity:", capacity, "kg")
            print("Selected Weight:", selected_weight, "kg")
            print("Total Parcel Value:", total_value)

        # 4. Dijkstra
        elif choice == "4":

            if selected is None:
                print("\nPlease generate the packing plan first.")
                continue

            if not selected:
                print("\nNo parcels selected for delivery.")
                continue

            distances, previous = dijkstra(graph, "W")

            print("\n========== SHORTEST PATHS ==========")

            for parcel in selected:
                destination = parcel["destination"]

                print(
                    "Warehouse to", destination,
                    "| Distance:", distances[destination], "km"
                )

        # 5. Nearest Neighbour
        elif choice == "5":

            if selected is None:
                print("\nPlease generate the packing plan first.")
                continue

            if not selected:
                print("\nNo parcels selected for delivery.")
                continue

            destinations = list(dict.fromkeys(
                parcel["destination"] for parcel in selected
            ))

            route, route_distance, complete_path = nearest_neighbour(
                graph, "W", destinations
            )

            print("\n========== FINAL DELIVERY ROUTE ==========")
            print("Delivery Order:", " -> ".join(route))
            print("Computed Graph Path:", " -> ".join(complete_path))
            print("Total Route Distance:", route_distance, "km")

        # 6. Complete project
        elif choice == "6":

            sorted_parcels = sort_parcels(parcels)

            print("\n========== SORTED PARCELS ==========")

            for parcel in sorted_parcels:
                print(
                    parcel["parcel_id"],
                    "| Recipient:", parcel["name"],
                    "| Priority:", parcel["priority"],
                    "| Deadline:", parcel["deadline"]
                )

            selected, selected_weight, total_value = knapsack(
                sorted_parcels, capacity
            )

            print("\n========== OPTIMAL PACKING PLAN ==========")

            for parcel in selected:
                print(
                    parcel["parcel_id"],
                    "| Recipient:", parcel["name"],
                    "| Destination:", parcel["destination"],
                    "| Weight:", parcel["weight"], "kg",
                    "| Value:", parcel["value"]
                )

            print("\nVehicle Capacity:", capacity, "kg")
            print("Selected Weight:", selected_weight, "kg")
            print("Total Parcel Value:", total_value)

            if not selected:
                print("No parcels selected for delivery.")
                continue

            distances, previous = dijkstra(graph, "W")

            print("\n========== SHORTEST PATHS ==========")

            for parcel in selected:
                destination = parcel["destination"]

                print(
                    "Warehouse to", destination,
                    "| Distance:", distances[destination], "km"
                )

            destinations = list(dict.fromkeys(
                parcel["destination"] for parcel in selected
            ))

            route, route_distance, complete_path = nearest_neighbour(
                graph, "W", destinations
            )

            print("\n========== FINAL DELIVERY ROUTE ==========")
            print("Delivery Order:", " -> ".join(route))
            print("Computed Graph Path:", " -> ".join(complete_path))
            print("Total Route Distance:", route_distance, "km")

            print("\n========== COURIER PLANNER SUMMARY ==========")

            print("Total Available Parcels:", len(parcels))
            print("Selected Parcels:", len(selected))
            print("Total Original Weight:", get_total_weight(parcels), "kg")
            print("Vehicle Capacity:", capacity, "kg")
            print("Selected Weight:", selected_weight, "kg")
            print("Maximum Selected Value:", total_value)
            print("Final Delivery Distance:", route_distance, "km")

        # 7. Exit
        elif choice == "7":

            print("\nThank you for using Mini Courier Planner!")
            break

        else:
            print("\nInvalid choice. Please enter a number from 1 to 7.")


if __name__ == "__main__":
    main()
