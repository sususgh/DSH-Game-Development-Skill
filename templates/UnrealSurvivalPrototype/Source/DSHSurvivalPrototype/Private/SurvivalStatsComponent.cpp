#include "SurvivalStatsComponent.h"

USurvivalStatsComponent::USurvivalStatsComponent()
{
    PrimaryComponentTick.bCanEverTick = true;
}

void USurvivalStatsComponent::BeginPlay()
{
    Super::BeginPlay();
    Health = MaxHealth;
    Hunger = MaxHunger;
    Thirst = MaxThirst;
}

void USurvivalStatsComponent::TickComponent(float DeltaTime, ELevelTick TickType, FActorComponentTickFunction* ThisTickFunction)
{
    Super::TickComponent(DeltaTime, TickType, ThisTickFunction);

    Hunger = FMath::Max(0.0f, Hunger - HungerDrainPerSecond * DeltaTime);
    Thirst = FMath::Max(0.0f, Thirst - ThirstDrainPerSecond * DeltaTime);

    if (Hunger <= 0.0f || Thirst <= 0.0f)
    {
        Health = FMath::Max(0.0f, Health - DepletionDamagePerSecond * DeltaTime);
    }
}

void USurvivalStatsComponent::RestoreHunger(float Amount)
{
    Hunger = FMath::Clamp(Hunger + FMath::Max(0.0f, Amount), 0.0f, MaxHunger);
}

void USurvivalStatsComponent::RestoreThirst(float Amount)
{
    Thirst = FMath::Clamp(Thirst + FMath::Max(0.0f, Amount), 0.0f, MaxThirst);
}

void USurvivalStatsComponent::RestoreHealth(float Amount)
{
    Health = FMath::Clamp(Health + FMath::Max(0.0f, Amount), 0.0f, MaxHealth);
}
