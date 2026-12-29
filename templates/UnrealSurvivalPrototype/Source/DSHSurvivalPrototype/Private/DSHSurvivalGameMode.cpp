#include "DSHSurvivalGameMode.h"
#include "DSHSurvivalCharacter.h"

ADSHSurvivalGameMode::ADSHSurvivalGameMode()
{
    DefaultPawnClass = ADSHSurvivalCharacter::StaticClass();
}
