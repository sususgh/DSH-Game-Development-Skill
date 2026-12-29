#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "ResourcePickup.generated.h"

class UStaticMeshComponent;
class ADSHSurvivalCharacter;

UCLASS()
class DSHSURVIVALPROTOTYPE_API AResourcePickup : public AActor
{
    GENERATED_BODY()

public:
    AResourcePickup();

    UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category="Pickup")
    TObjectPtr<UStaticMeshComponent> Mesh;

    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="Pickup")
    FName ResourceId = FName("Wood");

    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="Pickup", meta=(ClampMin="1"))
    int32 Amount = 1;

    UFUNCTION(BlueprintCallable, Category="Pickup")
    void Interact(ADSHSurvivalCharacter* Character);
};
