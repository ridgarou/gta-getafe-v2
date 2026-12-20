#pragma once

#include <cmath>
#include <cstddef>
#include <cstdint>
#include <optional>
#include <span>

// D01. Contrato portable para posiciones glTF crudas, antes de cualquier conversion del editor.
namespace Getafe::Geo
{
struct FPositionCm
{
    double North;
    double East;
    double Up;
};

struct FGltfMetres
{
    double X;
    double Y;
    double Z;
};

[[nodiscard]] constexpr FPositionCm ToWorld(FGltfMetres Point, FPositionCm Pivot = {})
{
    return {Pivot.North - Point.Z * 100.0, Pivot.East + Point.X * 100.0, Pivot.Up + Point.Y * 100.0};
}

[[nodiscard]] constexpr FGltfMetres ToLocal(FPositionCm World, FPositionCm Pivot = {})
{
    return {(World.East - Pivot.East) / 100.0, (World.Up - Pivot.Up) / 100.0,
            (Pivot.North - World.North) / 100.0};
}

// Devuelve el coste 0 para un punto bloqueado, nullopt si no hay muestra en esta celda.
// La esquina noroeste es inclusiva. En los limites sur y este se consulta la celda contigua.
[[nodiscard]] inline std::optional<std::uint8_t> SampleCost(
    std::span<const std::uint8_t> Samples, FPositionCm Point, FPositionCm Pivot,
    std::uint32_t Side, double StepCm)
{
    if (Side == 0 || !std::isfinite(StepCm) || StepCm <= 0.0 ||
        static_cast<std::uint64_t>(Side) * Side != Samples.size())
    {
        return std::nullopt;
    }
    const double HalfSide = Side * 0.5;
    const double Column = (Point.East - Pivot.East) / StepCm + HalfSide;
    const double Row = (Pivot.North - Point.North) / StepCm + HalfSide;
    if (!(Column >= 0.0 && Row >= 0.0 && Column < Side && Row < Side))
    {
        return std::nullopt;
    }
    return Samples[static_cast<std::size_t>(Row) * Side + static_cast<std::size_t>(Column)];
}
} // namespace Getafe::Geo
