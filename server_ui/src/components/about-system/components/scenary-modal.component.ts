import { NzInputModule } from 'ng-zorro-antd/input';
import { NzSelectModule } from 'ng-zorro-antd/select';
import { FormsModule, ReactiveFormsModule, ControlContainer, FormGroupDirective } from '@angular/forms';
import { NzFormModule } from 'ng-zorro-antd/form';
import { CdkTextareaAutosize } from '@angular/cdk/text-field';
import { Component, TemplateRef, viewChild } from '@angular/core';


@Component({
	selector: 'scenary-modal',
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
	templateUrl: './scenary-modal.component.html',
	styleUrl: './scenary-modal.component.scss',
})
export class ScenaryModalComponent {

	readonly formFieldsTpl = viewChild.required<TemplateRef<any>>('formFields');

}
