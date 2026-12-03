import { NzInputModule } from 'ng-zorro-antd/input';
import { NzSelectModule } from 'ng-zorro-antd/select';
import { FormsModule, ReactiveFormsModule, ControlContainer, FormGroupDirective } from '@angular/forms';
import { NzFormModule } from 'ng-zorro-antd/form';
import { CdkTextareaAutosize } from '@angular/cdk/text-field';
import { Component, inject, input, OnInit, TemplateRef, viewChild } from '@angular/core';
import { NZ_MODAL_DATA } from 'ng-zorro-antd/modal';


@Component({
	selector: 'add-task-modal',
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
	templateUrl: './add-task-modal.component.html',
	styleUrl: './add-task-modal.component.scss',
})
export class AddTaskModalComponent implements OnInit {

	readonly nzModalData = inject(NZ_MODAL_DATA).data;
	readonly formFieldsTpl = viewChild.required<TemplateRef<any>>('formFields');

	ngOnInit(): void {
		console.log(this.nzModalData)
	}

	public getTasksFunctions() {
		return this.nzModalData.taskFunctions
	}

}
