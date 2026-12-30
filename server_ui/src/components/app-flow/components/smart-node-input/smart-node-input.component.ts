import { Component, effect, forwardRef, input, signal } from '@angular/core';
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
import { NzSwitchModule } from 'ng-zorro-antd/switch';


export type FieldValue =
  | { type: 'literal'; value: string | boolean }
  | { type: 'constant'; key: string };

export interface ConstantOption {
  label: string;
  value: unknown;
}

@Component({
    selector: 'smart-node-input',
    standalone: true,
    imports: [
        FormsModule,
        NzInputModule,
        NzSelectModule,
        NzButtonModule,
        NzIconModule,
        NzTooltipModule,
        NzSpaceModule,
        NzSwitchModule,
    ],
    providers: [
        {
            provide: NG_VALUE_ACCESSOR,
            useExisting: forwardRef(() => SmartNodeInputComponent),
            multi: true,
        },
        {
            provide: NG_VALIDATORS,
            useExisting: forwardRef(() => SmartNodeInputComponent),
            multi: true,
        },
    ],
    templateUrl: './smart-node-input.component.html',
    styleUrl: './smart-node-input.component.scss',
})
export class SmartNodeInputComponent implements ControlValueAccessor, Validator {

    public inputType = input<'text' | 'number' | 'textarea' | 'select' | 'boolean'>('text');
    public label = input<string>();
    public constants = input<ConstantOption[]>([]);
    public required = input<boolean>(false);
    public placeholder = input<string | undefined>('Введите значение...');
    public state = signal<FieldValue>({ type: 'literal', value: '' });
    public isDisabled = signal<boolean>(false);

    private onChange: (val: FieldValue) => void = () => {};
    public onTouched: () => void = () => {};
    private onValidatorChange: () => void = () => {};

    constructor() {
        effect(() => {
            this.required();
            this.constants();
            this.onValidatorChange();
        });
    }

    public validate(): ValidationErrors | null {
        const current = this.state();

        if (this.required()) {
            let isEmpty = false;

            if (this.inputType() !== 'boolean' && current.type === 'literal') {
                isEmpty = !current.value || (current.value as string).trim() === '';
            } else if (current.type === 'constant') {
                isEmpty = !current.key;
            }

            if (isEmpty) {
                return { required: true };
            }
        }

        if (current.type === 'constant' && current.key) {
            const exists = this.constants().some((c) => c.value === current.key);
            if (!exists) {
                return { missingConstant: true };
            }
        }

        return null;
    }

    public registerOnValidatorChange(fn: () => void): void {
        this.onValidatorChange = fn;
    }

    public updateLiteral(value: string | boolean): void {
        this.state.set({ type: 'literal', value });
        this.emitChange();
    }

    public updateConstant(key: string): void {
        this.state.set({ type: 'constant', key });
        this.emitChange();
    }

    public toggleMode(): void {
        if (this.isDisabled()) return;

        this.state.update((prev) =>
            prev.type === 'literal'
            ? { type: 'constant', key: '' }
            : { type: 'literal', value: '' }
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
            this.state.set({ type: 'literal', value: this.inputType() === 'boolean' ? false : '' });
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
