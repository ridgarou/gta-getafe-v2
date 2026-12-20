// Lee los vectores que genera check_walk.mjs con los datos verificados de la entrega.
#include "Getafe/Geo/GetafeCell.h"

#include <iostream>
#include <vector>

using Getafe::Geo::FPositionCm;
using Getafe::Geo::SampleCost;
using Getafe::Geo::ToWorld;

struct FCell
{
    FPositionCm Pivot;
    std::vector<std::uint8_t> Costs;
};

int main()
{
    std::ios::sync_with_stdio(false);
    std::cin.tie(nullptr);
    std::uint32_t Count, Side, Frames, Limits;
    double Step;
    if (!(std::cin >> Count >> Side >> Step >> Frames >> Limits) ||
        Count != 7 || Side != 200 || Step != 50 || Frames < 2 || Frames > 100000 ||
        Limits != Count * 54)
    {
        std::cerr << "Unexpected Centro reference header\n";
        return 1;
    }

    std::vector<FCell> Cells(Count);
    for (FCell& Cell : Cells)
    {
        FPositionCm& Pivot = Cell.Pivot;
        if (!(std::cin >> Pivot.North >> Pivot.East >> Pivot.Up) || Pivot.Up != 0)
        {
            return 1;
        }
        Cell.Costs.resize(Side * Side);
        for (std::uint8_t& Cost : Cell.Costs)
        {
            unsigned int Value;
            if (!(std::cin >> Value) || Value > 255)
            {
                return 1;
            }
            Cost = static_cast<std::uint8_t>(Value);
        }
        // Las filas avanzan al sur, el eje Z de glTF. El origen local es el centro.
        for (std::uint32_t Row = 0; Row < Side; ++Row)
        {
            for (std::uint32_t Column = 0; Column < Side; ++Column)
            {
                const double X = (Column + 0.5 - Side * 0.5) * Step / 100;
                const double Z = (Row + 0.5 - Side * 0.5) * Step / 100;
                const auto Point = ToWorld({X, 0, Z}, Pivot);
                if (SampleCost(Cell.Costs, Point, Pivot, Side, Step) != Cell.Costs[Row * Side + Column])
                {
                    std::cerr << "Wrong sample at " << Row << ", " << Column << '\n';
                    return 1;
                }
            }
        }
    }

    for (std::uint32_t I = 0; I < Frames + Limits; ++I)
    {
        FPositionCm Point{};
        int Owner, Expected;
        if (!(std::cin >> Point.North >> Point.East >> Owner >> Expected) ||
            Owner < -1 || Owner >= static_cast<int>(Count) || (I < Frames && Expected <= 0))
        {
            return 1;
        }
        int Found = -1;
        int Value = -1;
        for (std::uint32_t J = 0; J < Count; ++J)
        {
            const FCell& Cell = Cells[J];
            const auto Cost = SampleCost(Cell.Costs, Point, Cell.Pivot, Side, Step);
            if (Cost.has_value())
            {
                if (Found != -1)
                {
                    std::cerr << "Duplicate cell at probe " << I << '\n';
                    return 1;
                }
                Found = static_cast<int>(J);
                Value = *Cost;
            }
        }
        if (Found != Owner || Value != Expected)
        {
            std::cerr << "Probe " << I << " (N,E cm " << Point.North << ", " << Point.East
                      << ") expected cell/cost " << Owner << '/' << Expected
                      << " got " << Found << '/' << Value << '\n';
            return 1;
        }
    }
    std::cin >> std::ws;
    if (!std::cin.eof())
    {
        return 1;
    }
    std::cout << "Centro | " << Count * Side * Side << " samples, "
              << Frames << " walk positions, " << Limits << " boundary probes OK\n";
}
