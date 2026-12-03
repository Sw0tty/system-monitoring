import { Component, Type, inject } from '@angular/core';
import { CommonModule } from '@angular/common';
import { FormGroup, ReactiveFormsModule } from '@angular/forms';
import { NZ_MODAL_DATA, NzModalRef } from 'ng-zorro-antd/modal';
import { NzFormModule } from 'ng-zorro-antd/form';
import { NzButtonModule } from 'ng-zorro-antd/button';

export interface IFormModalData {
    form: FormGroup;
    component: Type<any>;
    submitText?: string;
}

@Component({
    selector: 'universal-form-modal',
    standalone: true,
    imports: [CommonModule, ReactiveFormsModule, NzFormModule, NzButtonModule],
    templateUrl: './universal-form-modal.component.html',
    styleUrl: './universal-form-modal.component.scss',
})
export class UniversalFormModalComponent {
    readonly data = inject<IFormModalData>(NZ_MODAL_DATA);
    private readonly modalRef = inject(NzModalRef);

    public get isValid() {
		return this.data.form.valid;
	}

    submit(): void {
        if (this.data.form.valid) {
            this.modalRef.close(this.data.form.getRawValue());
            return;
        }

        Object.values(this.data.form.controls).forEach(control => {
            if (control.invalid) {
                control.markAsDirty();
                control.updateValueAndValidity({ onlySelf: true });
            }
        });
    }

    cancel(): void {
        this.modalRef.destroy();
    }
}
