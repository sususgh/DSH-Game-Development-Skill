#pragma once

#include "CoreMinimal.h"
#include "Components/ActorComponent.h"
#include "SurvivalStatsComponent.generated.h"

UCLASS(ClassGroup=(DSH), meta=(BlueprintSpawnableComponent))
class DSHSURVIVALPROTOTYPE_API USurvivalStatsComponent : public UActorComponent
{
    GENERATED_BODY()

public:
    USurvivalStatsComponent();

    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="Survival", meta=(ClampMin="1.0"))
    float MaxHealth = 100.0f;

    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="Survival", meta=(ClampMin="1.0"))
    float MaxHunger = 100.0f;

    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="Survival", meta=(ClampMin="1.0"))
    float MaxThirst = 100.0f;

    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="Survival")
    float HungerDrainPerSecond = 0.08f;

    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="Survival")
    float ThirstDrainPerSecond = 0.12f;

    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="Survival")
    float DepletionDamagePerSecond = 2.0f;

    UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category="Survival")
    float Health = 100.0f;

    UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category="Survival")
    float Hunger = 100.0f;

    UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category="Survival")
    float Thirst = 100.0f;

    UFUNCTION(BlueprintCallable, Category="Survival")
    void RestoreHunger(float Amount);

    UFUNCTION(BlueprintCallable, Category="Survival")
    void RestoreThirst(float Amount);

    UFUNCTION(BlueprintCallable, Category="Survival")
    void RestoreHealth(float Amount);

protected:
    virtual void BeginPlay() override;
    virtual void TickComponent(float DeltaTime, ELevelTick TickType, FActorComponentTickFunction* ThisTickFunction) override;
};
