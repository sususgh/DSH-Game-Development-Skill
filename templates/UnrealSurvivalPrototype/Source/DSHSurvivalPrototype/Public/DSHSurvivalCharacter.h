#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Character.h"
#include "DSHSurvivalCharacter.generated.h"

class UCameraComponent;
class USpringArmComponent;
class USurvivalStatsComponent;

UCLASS()
class DSHSURVIVALPROTOTYPE_API ADSHSurvivalCharacter : public ACharacter
{
    GENERATED_BODY()

public:
    ADSHSurvivalCharacter();

    UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category="Camera")
    TObjectPtr<USpringArmComponent> CameraBoom;

    UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category="Camera")
    TObjectPtr<UCameraComponent> FollowCamera;

    UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category="Survival")
    TObjectPtr<USurvivalStatsComponent> SurvivalStats;

    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="Movement")
    float SprintSpeed = 750.0f;

    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="Interaction")
    float InteractionDistance = 350.0f;

    UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category="Inventory")
    TMap<FName, int32> Inventory;

    UFUNCTION(BlueprintCallable, Category="Inventory")
    void AddResource(FName ResourceId, int32 Amount);

protected:
    virtual void SetupPlayerInputComponent(UInputComponent* PlayerInputComponent) override;

private:
    void MoveForward(float Value);
    void MoveRight(float Value);
    void Turn(float Value);
    void LookUp(float Value);
    void StartSprint();
    void StopSprint();
    void Interact();
    float DefaultWalkSpeed = 600.0f;
};
