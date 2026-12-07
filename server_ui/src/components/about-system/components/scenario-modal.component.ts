import { NzInputModule } from 'ng-zorro-antd/input';
import { NzSelectModule } from 'ng-zorro-antd/select';
import { FormsModule, ReactiveFormsModule, ControlContainer, FormGroupDirective } from '@angular/forms';
import { NzFormModule } from 'ng-zorro-antd/form';
import { CdkTextareaAutosize } from '@angular/cdk/text-field';
import { Component, inject, signal, Signal, TemplateRef, viewChild } from '@angular/core';
import { AppFlowComponent } from '../../app-flow/app-flow.component';
import { NZ_MODAL_DATA } from 'ng-zorro-antd/modal';


@Component({
	selector: 'scenario-modal',
	imports: [
		NzInputModule,
		NzSelectModule,
		NzFormModule,
		ReactiveFormsModule,
		FormsModule,
		CdkTextareaAutosize,
		AppFlowComponent,
	],
	viewProviders: [
		{ provide: ControlContainer, useExisting: FormGroupDirective }
	],
	templateUrl: './scenario-modal.component.html',
	styleUrl: './scenario-modal.component.scss',
})
export class ScenarioModalComponent {

	private readonly modalData = inject<{ isModalReady?: Signal<boolean> }>(NZ_MODAL_DATA, { optional: true });
	readonly formFieldsTpl = viewChild.required<TemplateRef<any>>('formFields');
	readonly isModalReady = this.modalData?.isModalReady ?? signal(true);

}
