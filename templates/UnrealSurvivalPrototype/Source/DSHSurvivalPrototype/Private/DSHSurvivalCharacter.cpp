#include "DSHSurvivalCharacter.h"

#include "Camera/CameraComponent.h"
#include "Components/CapsuleComponent.h"
#include "Components/InputComponent.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "GameFramework/SpringArmComponent.h"
#include "SurvivalStatsComponent.h"
#include "ResourcePickup.h"

ADSHSurvivalCharacter::ADSHSurvivalCharacter()
{
    PrimaryActorTick.bCanEverTick = false;

    bUseControllerRotationPitch = false;
    bUseControllerRotationYaw = false;
    bUseControllerRotationRoll = false;

    GetCharacterMovement()->bOrientRotationToMovement = true;
    GetCharacterMovement()->RotationRate = FRotator(0.0f, 540.0f, 0.0f);
    GetCharacterMovement()->JumpZVelocity = 500.0f;
    GetCharacterMovement()->AirControl = 0.35f;
    GetCharacterMovement()->MaxWalkSpeed = DefaultWalkSpeed;

    CameraBoom = CreateDefaultSubobject<USpringArmComponent>(TEXT("CameraBoom"));
    CameraBoom->SetupAttachment(RootComponent);
    CameraBoom->TargetArmLength = 350.0f;
    CameraBoom->bUsePawnControlRotation = true;

    FollowCamera = CreateDefaultSubobject<UCameraComponent>(TEXT("FollowCamera"));
    FollowCamera->SetupAttachment(CameraBoom, USpringArmComponent::SocketName);
    FollowCamera->bUsePawnControlRotation = false;

    SurvivalStats = CreateDefaultSubobject<USurvivalStatsComponent>(TEXT("SurvivalStats"));
}

void ADSHSurvivalCharacter::SetupPlayerInputComponent(UInputComponent* PlayerInputComponent)
{
    Super::SetupPlayerInputComponent(PlayerInputComponent);

    check(PlayerInputComponent);
    PlayerInputComponent->BindAxis("MoveForward", this, &ADSHSurvivalCharacter::MoveForward);
    PlayerInputComponent->BindAxis("MoveRight", this, &ADSHSurvivalCharacter::MoveRight);
    PlayerInputComponent->BindAxis("Turn", this, &ADSHSurvivalCharacter::Turn);
    PlayerInputComponent->BindAxis("LookUp", this, &ADSHSurvivalCharacter::LookUp);
    PlayerInputComponent->BindAction("Jump", IE_Pressed, this, &ACharacter::Jump);
    PlayerInputComponent->BindAction("Jump", IE_Released, this, &ACharacter::StopJumping);
    PlayerInputComponent->BindAction("Sprint", IE_Pressed, this, &ADSHSurvivalCharacter::StartSprint);
    PlayerInputComponent->BindAction("Sprint", IE_Released, this, &ADSHSurvivalCharacter::StopSprint);
    PlayerInputComponent->BindAction("Interact", IE_Pressed, this, &ADSHSurvivalCharacter::Interact);
}

void ADSHSurvivalCharacter::MoveForward(float Value)
{
    if (Controller && !FMath::IsNearlyZero(Value))
    {
        const FRotator YawRotation(0.0f, Controller->GetControlRotation().Yaw, 0.0f);
        AddMovementInput(FRotationMatrix(YawRotation).GetUnitAxis(EAxis::X), Value);
    }
}

void ADSHSurvivalCharacter::MoveRight(float Value)
{
    if (Controller && !FMath::IsNearlyZero(Value))
    {
        const FRotator YawRotation(0.0f, Controller->GetControlRotation().Yaw, 0.0f);
        AddMovementInput(FRotationMatrix(YawRotation).GetUnitAxis(EAxis::Y), Value);
    }
}

void ADSHSurvivalCharacter::Turn(float Value)
{
    AddControllerYawInput(Value);
}

void ADSHSurvivalCharacter::LookUp(float Value)
{
    AddControllerPitchInput(Value);
}

void ADSHSurvivalCharacter::StartSprint()
{
    GetCharacterMovement()->MaxWalkSpeed = SprintSpeed;
}

void ADSHSurvivalCharacter::StopSprint()
{
    GetCharacterMovement()->MaxWalkSpeed = DefaultWalkSpeed;
}

void ADSHSurvivalCharacter::AddResource(FName ResourceId, int32 Amount)
{
    if (ResourceId.IsNone() || Amount <= 0)
    {
        return;
    }

    Inventory.FindOrAdd(ResourceId) += Amount;
}

void ADSHSurvivalCharacter::Interact()
{
    if (!FollowCamera)
    {
        return;
    }

    const FVector Start = FollowCamera->GetComponentLocation();
    const FVector End = Start + FollowCamera->GetForwardVector() * InteractionDistance;

    FCollisionQueryParams QueryParams(SCENE_QUERY_STAT(DSHInteraction), false, this);
    FHitResult Hit;
    if (GetWorld()->LineTraceSingleByChannel(Hit, Start, End, ECC_Visibility, QueryParams))
    {
        if (AResourcePickup* Pickup = Cast<AResourcePickup>(Hit.GetActor()))
        {
            Pickup->Interact(this);
        }
    }
}
