#include "ResourcePickup.h"

#include "Components/StaticMeshComponent.h"
#include "DSHSurvivalCharacter.h"

AResourcePickup::AResourcePickup()
{
    PrimaryActorTick.bCanEverTick = false;
    Mesh = CreateDefaultSubobject<UStaticMeshComponent>(TEXT("Mesh"));
    SetRootComponent(Mesh);
    Mesh->SetCollisionProfileName(TEXT("BlockAllDynamic"));
}

void AResourcePickup::Interact(ADSHSurvivalCharacter* Character)
{
    if (!IsValid(Character) || ResourceId.IsNone() || Amount <= 0)
    {
        return;
    }

    Character->AddResource(ResourceId, Amount);
    Destroy();
}
