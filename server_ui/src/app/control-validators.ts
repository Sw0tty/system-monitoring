import { AbstractControl, ValidationErrors, ValidatorFn } from '@angular/forms';


export function dynamicUniqueValidator(getExistingKeys: () => string[]): ValidatorFn {
    return (control: AbstractControl): ValidationErrors | null => {
        const value = control.value?.trim();
        if (!value) {
            return null;
        }

        const isDuplicate = getExistingKeys().includes(value);
        return isDuplicate ? { duplicateKey: true } : null;
    };
}
