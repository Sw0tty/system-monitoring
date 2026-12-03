import { Component, input, output } from '@angular/core';
import { NzModalModule } from 'ng-zorro-antd/modal';
import { NzInputModule } from 'ng-zorro-antd/input';
import { NzSelectModule } from 'ng-zorro-antd/select';
import { FormControl, FormGroup, FormsModule, ReactiveFormsModule, Validators } from '@angular/forms';
import { NzFormModule } from 'ng-zorro-antd/form';
import { CdkTextareaAutosize } from '@angular/cdk/text-field';
import { ISystemNew } from '../systems-list.component';


@Component({
	selector: 'add-system-modal',
	imports: [
		NzModalModule,
		NzInputModule,
		NzSelectModule,
		NzFormModule,
		ReactiveFormsModule,
		FormsModule,
		CdkTextareaAutosize,
	],
	templateUrl: './add-system-modal.component.html',
	styleUrl: './add-system-modal.component.scss',
})
export class AddSystemModalComponent {
	
    isVisible = input<boolean>(false);
    isLoading = input<boolean>(false);
    onClose = output<void>();
    onOk = output<any>();

	protected readonly protocols = [
		{ label: "http://", value: "http://" },
		{ label: "https://", value: "https://" },
	]

	protected readonly domains = [
		{ label: ".com", value: ".com" },
		{ label: ".ru", value: ".ru" },
		{ label: ".jp", value: ".jp" },
		{ label: ".cn", value: ".cn" },
		{ label: ".org", value: ".org" },
	]

	public get isValid() {
		return this.formGroup.valid;
	}

    protected formGroup = new FormGroup({
		name: new FormControl('', [Validators.required]),
		protocol: new FormControl('', [Validators.required]),
		domainName: new FormControl('', [Validators.required]),
		domain: new FormControl('', [Validators.required]),
		description: new FormControl(null, []),
    });

	private getUrl() {
		return [
			this.formGroup.controls['protocol'].value,
			this.formGroup.controls['domainName'].value,
			this.formGroup.controls['domain'].value
		].join('');
	}

	public onOkHandler() {
		this.onOk.emit({
			name: this.formGroup.controls['name'].value,
			url: this.getUrl(),
			description: this.formGroup.controls['description'].value
		} as ISystemNew);
	}

	public onCancelHandler() {
		this.onClose.emit();
		this.formGroup.reset();
	}

}
