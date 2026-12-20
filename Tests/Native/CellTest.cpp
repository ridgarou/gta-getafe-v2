#include "Getafe/Geo/GetafeCell.h"

#include <array>
#include <cassert>
#include <iostream>
#include <limits>

using Getafe::Geo::FGltfMetres;
using Getafe::Geo::FPositionCm;
using Getafe::Geo::SampleCost;
using Getafe::Geo::ToLocal;
using Getafe::Geo::ToWorld;

constexpr FPositionCm Pivot{-5000.0, -5000.0, 0.0};
constexpr FPositionCm Plaza = ToWorld({37.0, -1.935114, 46.0}, Pivot);
static_assert(Plaza.North == -9600.0 && Plaza.East == -1300.0);
static_assert(ToWorld({1, 0, 0}).East == 100);
static_assert(ToWorld({0, 1, 0}).Up == 100);
static_assert(ToWorld({0, 0, 1}).North == -100);
static_assert(ToLocal(Plaza, Pivot).X == 37.0 && ToLocal(Plaza, Pivot).Z == 46.0);

int main()
{
    assert(std::abs(Plaza.Up + 193.5114) < 1e-8);
    const FPositionCm Position{520.0, 10380.0, -100.0};
    const FPositionCm Cell{5000.0, 15000.0, 0.0};
    const FGltfMetres Local = ToLocal(Position, Cell);
    const FPositionCm Restored = ToWorld(Local, Cell);
    assert(std::abs(Restored.North - Position.North) < 1e-8);
    assert(std::abs(Restored.East - Position.East) < 1e-8);
    assert(std::abs(Restored.Up - Position.Up) < 1e-8);

    constexpr std::array<std::uint8_t, 4> Pixels{0, 5, 1, 3};
    assert(SampleCost(Pixels, {50, -50, 0}, {}, 2, 50) == 0);
    assert(SampleCost(Pixels, {50, 0, 12}, {}, 2, 50) == 5);
    assert(SampleCost(Pixels, {0, -50, -40}, {}, 2, 50) == 1);
    assert(SampleCost(Pixels, {0, 0, 0}, {}, 2, 50) == 3);
    assert(!SampleCost(Pixels, {-50, 0, 0}, {}, 2, 50));
    assert(!SampleCost(Pixels, {0, 50, 0}, {}, 2, 50));
    assert(!SampleCost(Pixels, {50.01, 0, 0}, {}, 2, 50));
    assert(!SampleCost(Pixels, {0, -50.01, 0}, {}, 2, 50));
    assert(!SampleCost(Pixels, {std::numeric_limits<double>::quiet_NaN(), 0, 0}, {}, 2, 50));
    assert(!SampleCost(Pixels, {}, {}, 2, 0));
    assert(!SampleCost(Pixels, {}, {}, 2, std::numeric_limits<double>::infinity()));
    assert(!SampleCost(Pixels, {}, {}, 0, 50));
    assert(!SampleCost(Pixels, {}, {}, 65536, 50));
    assert(!SampleCost(Pixels, {}, {}, 3, 50));

    // Recorre los centros de una celda entera, con cambio de pivote y cota en cada muestra.
    std::array<std::uint8_t, 200 * 200> Costs{};
    for (std::size_t I = 0; I < Costs.size(); ++I)
    {
        Costs[I] = static_cast<std::uint8_t>((I * 83) % 251);
    }
    for (int Row = 0; Row < 200; ++Row)
    {
        for (int Column = 0; Column < 200; ++Column)
        {
            const FPositionCm Point = ToWorld({Column * 0.5 - 49.75, Row * 0.125, Row * 0.5 - 49.75}, Pivot);
            assert(SampleCost(Costs, Point, Pivot, 200, 50) == Costs[static_cast<std::size_t>(Row * 200 + Column)]);
        }
    }
    std::cout << "D01 | 40000 samples, NW/SE, invalid inputs, cm round-trip OK\n";
}
