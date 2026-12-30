import { KeyValuePipe } from '@angular/common';
import { NzInputModule } from 'ng-zorro-antd/input';
import { NzSelectModule } from 'ng-zorro-antd/select';
import { FormsModule, ReactiveFormsModule, ControlContainer, FormGroupDirective, FormGroup, FormBuilder, Validators, FormControl } from '@angular/forms';
import { NzFormModule } from 'ng-zorro-antd/form';
import { Component, inject, signal, Signal, TemplateRef, viewChild } from '@angular/core';
import { NZ_MODAL_DATA } from 'ng-zorro-antd/modal';
import { NzSpaceModule } from 'ng-zorro-antd/space';
import { NzButtonComponent } from 'ng-zorro-antd/button';
import { SmartNodeInputComponent } from '../smart-node-input/smart-node-input.component';
import { NzDropdownModule } from 'ng-zorro-antd/dropdown';
import { NzIconModule } from 'ng-zorro-antd/icon';
import { FlowNode } from '../../../../types/flow.type';
import { ConstNodeInputComponent } from '../const-node-input/const-node-input.component';


export type CommandFieldSchema = {
    key: string;
    label: string;
    type: 'text' | 'number' | 'select' | 'textarea' | 'boolean';
    placeholder?: string;
    options?: { label: string; value: any }[];
    defaultValue?: any;
};

export type CommandOption = {
    label: string;
    value: string;
    fields?: CommandFieldSchema[];
};

export type NodeCommands = {
    webCommands: any;
}

export type ModalData = {
    isModalReady?: Signal<boolean>;
    form: FormGroup;
    commands: NodeCommands;
    scenarioConstants?: { label: string, value: string }[];
    usedConstsInNodes?: Signal<{ [key: string]: FlowNode[] }>;
    editNodeHandler?: any;
}

@Component({
	selector: 'flow-node-modal',
	imports: [
		NzInputModule,
		NzSelectModule,
		NzFormModule,
		ReactiveFormsModule,
		FormsModule,
        KeyValuePipe,
        NzSpaceModule,
        NzButtonComponent,
        SmartNodeInputComponent,
        ConstNodeInputComponent,
        NzDropdownModule,
        NzIconModule,
	],
	viewProviders: [
		{ provide: ControlContainer, useExisting: FormGroupDirective }
	],
	templateUrl: './flow-node-modal.component.html',
	styleUrl: './flow-node-modal.component.scss',
})
export class FlowNodeModalComponent {

    private readonly fb = inject(FormBuilder);
	private readonly modalData = inject<ModalData>(NZ_MODAL_DATA, { optional: true });
	readonly formFieldsTpl = viewChild.required<TemplateRef<any>>('formFields');
	readonly isModalReady = this.modalData?.isModalReady ?? signal(true);
    public form = this.modalData!.form;
    public commands = this.modalData!.commands;
    public scenarioConstants = this.modalData?.scenarioConstants;
    public usedConstsInNodes = this.modalData?.usedConstsInNodes;
    public editNodeHandler = this.modalData?.editNodeHandler;

    public conditionFunctions = signal<{ label: string; value: any }[]>([
        { label: 'URL содержит', value: 'url_contains' },
        { label: 'Есть элемент(-ы)', value: 'exists' },
        { label: 'Элемент(-ы) видны', value: 'visible' },
        { label: 'Содержит класс', value: 'contains_class' },
        { label: 'Есть элемент с id', value: 'element_with_id' },
        { label: 'Есть элемет с текстом', value: 'element_with_text_exists' },
        { label: 'Есть путь в системе', value: 'path_exists' },
        { label: 'Есть файл с названием сегодняшней даты', value: 'file_with_today_date_pattern_exists' },
    ]);

    public readonly conditionCommandsFieldsMap: Record<string, CommandFieldSchema[]> = {
        url_contains: [
            { key: 'expected_value', label: 'Искомая строка', type: 'text', placeholder: 'Строка' }
        ],
        exists: [
            { key: 'selector', label: 'CSS селектор', type: 'text', placeholder: 'CSS селектор' }
        ],
        visible: [
            { key: 'selector', label: 'CSS селектор', type: 'text', placeholder: 'CSS селектор' }
        ],
        contains_class: [
            { key: 'selector', label: 'CSS селектор', type: 'text', placeholder: 'CSS селектор' },
            { key: 'class_name', label: '', type: 'text', placeholder: 'Наименование класса' },
        ],
        element_with_id: [
            { key: 'selector', label: 'CSS селектор', type: 'text', placeholder: 'CSS селектор' },
            { key: 'id_name', label: '', type: 'text', placeholder: 'Наименование id' },
        ],
        element_with_text: [
            { key: 'element_text', label: '', type: 'text', placeholder: 'Текст в элементе' }
        ],
        path_exists: [
            { key: 'path', label: '', type: 'text', placeholder: 'Путь' }
        ],
        file_with_today_date_pattern_exists: [
            { key: 'path', label: '', type: 'text', placeholder: 'C:/Files/File_$TODAY$_for_task.docx' }
        ],
        element_with_text_exists: [
            { key: 'text', label: '', type: 'text', placeholder: 'Текст для поиска' }
        ]
    };

    public readonly webCommandsFieldsMap: Record<string, CommandFieldSchema[]> = {
        fill_input: [
            { key: 'selector', label: '', type: 'text', placeholder: 'CSS селектор или связанный label' },
            { key: 'value', label: '', type: 'text', placeholder: 'Строка' },
            { key: 'press_enter', label: 'Подтвердить ввод:', type: 'boolean' },
        ],
        click_element: [
            { key: 'selector', label: '', type: 'text', placeholder: 'CSS селектор' },
            { key: 'delay', label: '', type: 'number', placeholder: 'Задержка перед нажатием' },
        ],
        click_element_with_text: [
            { key: 'text', label: '', type: 'text', placeholder: 'Текст в элементе' },
            { key: 'delay', label: '', type: 'number', placeholder: 'Задержка перед нажатием' },
            { key: 'exact', label: 'Точное совпадение:', type: 'boolean' },
        ],
        click_element_with_title: [
            { key: 'text', label: '', type: 'text', placeholder: 'Текст подписи' },
            { key: 'delay', label: '', type: 'number', placeholder: 'Задержка перед нажатием' },
            { key: 'exact', label: 'Точное совпадение:', type: 'boolean' },
        ],
        wait: [
            { key: 'delay', label: '', type: 'number', defaultValue: 0, placeholder: 'Задержка' },
        ],
        wait_for_element: [
            { key: 'selector', label: '', type: 'text', placeholder: 'CSS селектор' },
            { key: 'timeout', label: '', type: 'number', defaultValue: 5, placeholder: 'Задержка в секундах' },
        ],
        wait_for_network: [
            { key: 'timeout', label: '', type: 'number', defaultValue: 30, placeholder: 'Задержка в секундах' },
        ],
        wait_for_url: [
            { key: 'timeout', label: '', type: 'number', defaultValue: 30, placeholder: 'Задержка в секундах' },
        ],
        fill_input_with_file: [
            { key: 'selector', label: '', type: 'text', placeholder: 'CSS селектор' },
            { key: 'path', label: '', type: 'text', placeholder: 'Путь' },
        ],
        change_combobox_value: [
            { key: 'selector', label: '', type: 'text', placeholder: 'CSS селектор или связанный label' },
            { key: 'value', label: '', type: 'text', placeholder: 'Значение' },
        ],
        // TODO
        // goto_url: [
        //     { key: 'url', label: '', type: 'text', placeholder: 'https://example.com' },
        // ],
    };

    constructor() {
        this.syncDataControlsWithSchema();
    }

    private getDefaultControlValue(isBooleanType: boolean) {
        return { type: 'literal', value: isBooleanType ? false : null };
    }

    private syncDataControlsWithSchema() {
        console.log(this.form);
        const dataGroup = this.dataGroup;
        const funcName = dataGroup?.get('function')?.value;

        if (!dataGroup || !funcName) {
            return;
        }

        const schemaFields = this.getNodeFields(funcName);

        for (const field of schemaFields) {
            if (field.key === 'function') continue;

            if (!dataGroup.contains(field.key)) {
                const validators = field.type === 'boolean' ? [] : [Validators.required];
                dataGroup.addControl(field.key, this.fb.control(this.getDefaultControlValue(field.type === 'boolean'), validators));
            }
        }
    }

    public getNodeType() {
        return this.form.controls['type'].value;
    }

    public getCommands() {
        if (this.getNodeType() === 'condition') {
            return this.conditionFunctions();
        } else if (this.getNodeType() === 'linear') {
            return this.commands.webCommands;
        }
    }

    public getNodeFields(functionName?: string): CommandFieldSchema[] {
        if (!functionName) return [];
        if (this.getNodeType() === 'condition') {
            return this.conditionCommandsFieldsMap[functionName] ?? [];
        } else if (this.getNodeType() === 'linear') {
            return this.webCommandsFieldsMap[functionName] ?? [];
        }
        return [];
    }

    private buildDataGroup(funcName: string): FormGroup {
        const fields = this.getNodeFields(funcName);
        
        const controls: Record<string, FormControl> = {
            function: this.fb.control(funcName, Validators.required),
        };

        for (const field of fields) {
            if (field.key === 'function') continue;
            if (field.type === 'boolean') {
                controls[field.key] = this.fb.control(this.getDefaultControlValue(true));
            } else {
                controls[field.key] = this.fb.control(this.getDefaultControlValue(false), [Validators.required]);
            }
        }

        return this.fb.group(controls);
    }

    public onNodeFunctionChange(selectedFunction: string): void {
        this.form.setControl('data', this.buildDataGroup(selectedFunction));
    }

    public isNodeWithFunction() {
        return (this.form.controls['data'] as FormGroup).contains('function');
    }

    public isNodeHaveDataKeys() {
        return Object.keys((this.form.controls['data'] as FormGroup).controls).length > 0
    }

    public get dataGroup(): FormGroup {
        return this.form.get('data') as FormGroup;
    }

    public addConstToNode(): void {
        const dataFormGroup = this.form.controls['data'] as FormGroup;
        const constControl = this.fb.control({
            label: '',
            type: 'literal',
            value: '',
        })
        dataFormGroup.addControl(`const-${Date.now()}`, constControl);
    }

    public deleteConstFromNode(constId: string): void {
        const dataFormGroup = this.form.controls['data'] as FormGroup;
        dataFormGroup.removeControl(constId);
    }

    public constantUsedInNodes(constId: string): boolean {
        return !!this.usedConstsInNodes && !!this.usedConstsInNodes()[constId];
    }

    public getNodesWithConstant(constId: string) {
        if (!!this.usedConstsInNodes) {
            return this.usedConstsInNodes()[constId]
        }
        return [];
    }

}
