import { Component, effect, forwardRef, input, output, signal } from '@angular/core';
import {
  ControlValueAccessor,
  FormsModule,
  NG_VALIDATORS,
  NG_VALUE_ACCESSOR,
  ValidationErrors,
  Validator,
} from '@angular/forms';
import { NzButtonModule } from 'ng-zorro-antd/button';
import { NzIconModule } from 'ng-zorro-antd/icon';
import { NzInputModule } from 'ng-zorro-antd/input';
import { NzSelectModule } from 'ng-zorro-antd/select';
import { NzTooltipModule } from 'ng-zorro-antd/tooltip';
import { NzSpaceModule } from 'ng-zorro-antd/space';
import { NzDropdownModule } from 'ng-zorro-antd/dropdown';


export type FieldValue = { label: string; type: 'literal' | 'constant'; value: string };

export interface ConstantOption {
  label: string;
  value: unknown;
}

@Component({
    selector: 'const-node-input',
    standalone: true,
    imports: [
        FormsModule,
        NzInputModule,
        NzSelectModule,
        NzButtonModule,
        NzIconModule,
        NzTooltipModule,
        NzSpaceModule,
        NzDropdownModule,
    ],
    providers: [
        {
            provide: NG_VALUE_ACCESSOR,
            useExisting: forwardRef(() => ConstNodeInputComponent),
            multi: true,
        },
        {
            provide: NG_VALIDATORS,
            useExisting: forwardRef(() => ConstNodeInputComponent),
            multi: true,
        },
    ],
    templateUrl: './const-node-input.component.html',
    styleUrl: './const-node-input.component.scss',
})
export class ConstNodeInputComponent implements ControlValueAccessor, Validator {

    public inputType = input<'text' | 'number' | 'textarea' | 'select'>('text');
    public required = input<boolean>(false);
    public placeholder = input<string>('Введите значение...');
    public state = signal<FieldValue>({ label: '', type: 'literal', value: '' });
    public isDisabled = signal<boolean>(false);
    public getUsedInNodes = input<any>();
    public onEdit = output<void>();
    public onDelete = output<void>();
    public constTypeValues: ConstantOption[] = [
        { label: 'Сегодняшнее число', value: 'TODAY_DAY' },
        { label: 'Нынешний месяц (цифрой)', value: 'NOW_MONTH_NUMBER' },
        { label: 'Нынешний месяц (наименование)', value: 'NOW_MONTH_WORD' },
        { label: 'Нынешний год (полный)', value: 'NOW_YEAR_FULL' },
        { label: 'Нынешний год (короткий)', value: 'NOW_YEAR_SHORT' },
    ];

    private onChange: (val: FieldValue) => void = () => {};
    public onTouched: () => void = () => {};
    private onValidatorChange: () => void = () => {};

    constructor() {
        effect(() => {
            this.required();
            this.constTypeValues;
            this.onValidatorChange();
        });
    }

    public validate(): ValidationErrors | null {
        const current = this.state();

        if (this.required()) {
            const isEmptyLabel = !current.label || current.label.trim() === '';

            const isEmptyValue =
                current.type === 'literal'
                    ? !current.value || current.value.trim() === ''
                    : !current.value;

            if (isEmptyLabel || isEmptyValue) {
                return { required: true };
            }
        }

        if (current.type === 'constant' && current.value) {
            const exists = this.constTypeValues.some((c) => c.value === current.value);
            if (!exists) {
                return { missingConstant: true };
            }
        }

        return null;
    }

    public registerOnValidatorChange(fn: () => void): void {
        this.onValidatorChange = fn;
    }

    public updateLabel(label: string): void {
        this.state.set({ label: label, type: this.state().type, value: this.state().value });
        this.emitChange();
    }

    public updateValue(value: string): void {
        this.state.set({ label: this.state().label, type: this.state().type, value });
        this.emitChange();
    }

    public toggleMode(): void {
        if (this.isDisabled()) return;

        this.state.update((prev) =>
            ({ label: prev.label, type: prev.type === 'literal' ? 'constant' : 'literal', value: '' })
        );
        this.emitChange();
    }

    private emitChange(): void {
        this.onChange(this.state());
        this.onValidatorChange();
    }

    public writeValue(val: FieldValue | null): void {
        if (val) {
            this.state.set(val);
        } else {
            this.state.set({ label: '', type: 'literal', value: '' });
        }
    }

    public registerOnChange(fn: (val: FieldValue) => void): void {
        this.onChange = fn;
    }

    public registerOnTouched(fn: () => void): void {
        this.onTouched = fn;
    }

    public setDisabledState(isDisabled: boolean): void {
        this.isDisabled.set(isDisabled);
    }

}
