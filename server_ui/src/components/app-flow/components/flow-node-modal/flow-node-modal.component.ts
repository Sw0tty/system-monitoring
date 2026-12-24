import { NzInputModule } from 'ng-zorro-antd/input';
import { NzSelectModule } from 'ng-zorro-antd/select';
import { FormsModule, ReactiveFormsModule, ControlContainer, FormGroupDirective, FormGroup, FormBuilder, Validators, FormControl } from '@angular/forms';
import { NzFormModule } from 'ng-zorro-antd/form';
import { CdkTextareaAutosize } from '@angular/cdk/text-field';
import { Component, inject, signal, Signal, TemplateRef, viewChild } from '@angular/core';
import { NZ_MODAL_DATA } from 'ng-zorro-antd/modal';


export type CommandFieldSchema = {
    key: string;
    label: string;
    type: 'text' | 'number' | 'select' | 'textarea';
    placeholder?: string;
    options?: { label: string; value: any }[];
    defaultValue?: any;
};

export type CommandOption = {
    label: string;
    value: string;
    fields?: CommandFieldSchema[];
};

@Component({
	selector: 'flow-node-modal',
	imports: [
		NzInputModule,
		NzSelectModule,
		NzFormModule,
		ReactiveFormsModule,
		FormsModule,
		CdkTextareaAutosize,
	],
	viewProviders: [
		{ provide: ControlContainer, useExisting: FormGroupDirective }
	],
	templateUrl: './flow-node-modal.component.html',
	styleUrl: './flow-node-modal.component.scss',
})
export class FlowNodeModalComponent {

    private readonly fb = inject(FormBuilder);
	private readonly modalData = inject<{ isModalReady?: Signal<boolean>, form: FormGroup }>(NZ_MODAL_DATA, { optional: true });
	readonly formFieldsTpl = viewChild.required<TemplateRef<any>>('formFields');
	readonly isModalReady = this.modalData?.isModalReady ?? signal(true);
    public form = this.modalData!.form;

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
            { key: 'expected_value', label: '', type: 'text', placeholder: 'Строка' }
        ],
        exists: [
            { key: 'selector', label: '', type: 'text', placeholder: '#items-container' }
        ],
        visible: [
            { key: 'selector', label: '', type: 'text', placeholder: '#items-container' }
        ],
        contains_class: [
            { key: 'selector', label: '', type: 'text', placeholder: '#items-container' },
            { key: 'class_name', label: '', type: 'text', placeholder: 'Наименование класса' },
        ],
        element_with_id: [
            { key: 'selector', label: '', type: 'text', placeholder: '#items-container' },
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
            { key: 'selector', label: '', type: 'text', placeholder: '#email' },
            { key: 'value', label: '', type: 'text', placeholder: 'Строка' },
        ],
        click_element: [
            { key: 'selector', label: '', type: 'text', placeholder: '#element' },
            { key: 'delay', label: '', type: 'number', placeholder: 'Задержка перед нажатием' },
        ],
        click_element_with_text: [
            { key: 'text', label: '', type: 'text', placeholder: 'Текст' },
            { key: 'delay', label: '', type: 'number', placeholder: 'Задержка перед нажатием' },
        ],
        wait: [
            { key: 'delay', label: '', type: 'number', defaultValue: 0, placeholder: 'Задержка' },
        ],
        wait_for_element: [
            { key: 'selector', label: '', type: 'text', placeholder: '#element' },
            { key: 'timeout', label: '', type: 'number', defaultValue: 5, placeholder: 'Задержка в секундах' },
        ],
        wait_for_network: [
            { key: 'timeout', label: '', type: 'number', defaultValue: 30, placeholder: 'Задержка в секундах' },
        ],
        wait_for_url: [
            { key: 'timeout', label: '', type: 'number', defaultValue: 30, placeholder: 'Задержка в секундах' },
        ],
        fill_input_with_file: [
            { key: 'selector', label: '', type: 'text', placeholder: '#element' },
            { key: 'path', label: '', type: 'text', placeholder: 'Путь' },
        ],
        change_combobox_value: [
            { key: 'selector', label: '', type: 'text', placeholder: '#items-container' },
            { key: 'value', label: '', type: 'text', placeholder: 'Системное значение' },
        ],
        // TODO
        // goto_url: [
        //     { key: 'url', label: '', type: 'text', placeholder: 'https://example.com' },
        // ],
    };

    public getNodeFields(commandsType: string, functionName?: string): CommandFieldSchema[] {
        if (!functionName) return [];
        if (commandsType === 'condition') {
            return this.conditionCommandsFieldsMap[functionName] ?? [];
        } else if (commandsType === 'web') {
            return this.webCommandsFieldsMap[functionName] ?? [];
        }
        return [];
    }

    public test(modalData: any) {
        console.log(modalData.form.controls.data);
    }

    // private buildDataGroup(
    //     funcName: string,
    //     existingData: Record<string, any> = {}
    // ): FormGroup {
    //     const fields = this.getNodeFields('condition', funcName);
        
    //     const controls: Record<string, FormControl> = {
    //         function: this.fb.control(funcName, Validators.required),
    //     };

    //     for (const field of fields) {
    //     if (field.key === 'function') continue;

    //     const value = existingData[field.key] ?? field.defaultValue ?? null;
    //     const validators = field.required ? [Validators.required] : [];
    //     controls[field.key] = this.fb.control(value, validators);
    //     }

    //     // Обновляем список полей для @for синхронно с готовностью контролов в форме
    //     this.currentFields.set(fields);

    //     return this.fb.group(controls);
    // }

    public onNodeFunctionChange(selectedFunction: string): void {
        const fields = this.getNodeFields(selectedFunction);
        const nextData: Record<string, any> = { function: selectedFunction };

        for (const field of fields) {
            if (field.defaultValue !== undefined) {
                nextData[field.key] = field.defaultValue;
            }
        }

        // this.form.setControl('data', this.buildDataGroup(selectedFunction))

        console.log(this.form.controls['data'])

        // this.nodes.update((list) =>
        //     list.map((node) =>
        //         node.id === nodeId
        //             ? { ...node, data: nextData }
        //             : node
        //     )
        // );

        // const dynamicControls: Record<string, FormControl> = {};

        // for (const [key, value] of Object.entries(data.data ?? {})) {
        //     if (key !== 'function') {
        //         dynamicControls[key] = this.fb.control(value, [Validators.required]);
        //     }
        // }
        
        

        // const form = this.fb.group({
        //     id: [null, []],
        //     parent_id: [null, []],
        //     name: [null, [Validators.required]],
        //     type: [null, [Validators.required]],
        //     position: [null, []],
        //     size: [null, []],
        //     data: this.fb.group({
        //         function: ['', Validators.required],
        //         ...dynamicControls,
        //     }),
        // });
    }

    public onFieldChange(nodeId: string, fieldKey: string, value: any): void {
        // this.nodes.update((list) =>
        //     list.map((node) =>
        //         node.id === nodeId ?
        //             {
        //                 ...node,
        //                 data: {
        //                     ...node.data,
        //                     [fieldKey]: value,
        //                 },
        //             }
        //             : node
        //     )
        // );
    }

}
